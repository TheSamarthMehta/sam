#!/usr/bin/env python3
"""Check the links between sam's documents in a project's docs/ folder.

Usage:
    python check_links.py [docs folder]          (default: docs)

sam's golden rule 2 (rules.md section 2): everything is linked by ID, both
ways. This script lists:

  UNKNOWN    an ID that is named somewhere but defined nowhere
  DUPLICATE  an ID that is defined twice
  ONE-WAY    A names B, but B doesn't name A
  ENTITY     entities.md says an entity follows a business rule, but the
             rule's "Applies to" doesn't name the entity (or the other way round)
  COUNT      the Modules table gives a module a number of features that
             doesn't match the features listed under it
  DROPPED    another file still names a question that was dropped or merged
             into another one: it should name the question it went to

Once step 3 has written roles.md, it also lists:

  ROLE       a role that a feature's "Used by", a workflow's "Who" or a column
             of the permissions or "Who sees what" tables names, but the Roles
             table doesn't define
  MATRIX     a feature with no row in the permissions tables, or whose "Used by"
             doesn't name exactly the roles that have a ✅ in its row
  MOVE       a workflow move made by a role that may not use the move's feature
  SEES       a row of the "Who sees what" table that names no entity of
             entities.md

An item is defined by a row of a table whose first header cell is "ID"
(business rules, legal rules, features, NFRs, open questions). Anywhere else,
an ID only has to point to an item that exists. A struck-through item, and a
question whose Status is "❌ Dropped", are kept as history: their own links
need no link back.

Three kinds of link need no link back:
  - between two items of the same kind ("see also": BR-07 -> BR-32)
  - between a business rule and a legal rule
  - from a question to the rule it is about (a rule doesn't list its questions)

Not checked: the SRS and its text copies (requirements/srs/), the project's
standards (standards/), quoted notes (lines starting with ">"), Change History
tables, and the SRS's own numbers ("SRS §4.2", "SRS FR-07").

Exit codes: 0 no problems, 1 problems listed, 2 wrong usage or the folder is missing.
Part of sam (Spec -> Approve -> Make). Python standard library only.
"""

import os
import re
import sys

ID_RE = re.compile(
    r"(?<![\w-])(?:"
    r"(?:BR|LR|NFR|Q)-\d{2,}"
    r"|CR-\d{3,}"
    r"|(?:F|SCR)-[A-Z]{3}-\d{2,}"
    r")(?![\w-])"
)
# "SRS §4.2", "SRS FR-07", "SRS p.12": the SRS's own numbers are not sam IDs.
SRS_REF_RE = re.compile(r"\bSRS\b[^,;|)]*")
# Columns that hold the SRS's own words and numbers (srs-coverage.md).
SKIP_COLUMNS = ("srs", "requirement", "page")
SKIP_DIRS = {os.path.join("requirements", "srs"), "standards"}
RULE_KINDS = ("BR", "LR")
ROLES_FILE = "roles.md"
SYSTEM = "system"
# "Teacher (assumed)", "(not decided: Q-61)": notes in brackets are not role names.
PAREN_RE = re.compile(r"\([^)]*\)")


def split_row(line):
    """Split a markdown table row into cells. An escaped pipe stays in its cell."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells, current, i = [], [], 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text) and text[i + 1] == "|":
            current.append("|")
            i += 2
            continue
        if ch == "|":
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(ch)
        i += 1
    cells.append("".join(current).strip())
    return cells


def is_separator(line):
    return bool(re.fullmatch(r"\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*", line))


def clean(cell):
    return cell.replace("~~", "").replace("**", "").replace("`", "").strip()


def ids_in(text):
    return ID_RE.findall(SRS_REF_RE.sub(" ", text))


def kind(item):
    """The ID's kind: BR, LR, NFR, Q, CR, F or SCR."""
    return item.split("-", 1)[0]


def role_names(cell):
    """The role names in a "Used by" or "Who" cell: 'Owner, Teacher (assumed)' -> ['Owner', 'Teacher']."""
    text = PAREN_RE.sub(" ", clean(cell))
    names = []
    for part in re.split(r"[,;/·]", text):
        part = " ".join(part.split()).strip(" .")
        if part and part not in ("—", "–", "-", "?"):
            names.append(part)
    return names


def names_text(names):
    return ", ".join(sorted(names)) if names else "nobody"


def needs_link_back(item, other):
    """item names other: must other name item too?"""
    a, b = kind(item), kind(other)
    if a == b:
        return False
    if a in RULE_KINDS and b in RULE_KINDS:
        return False
    if a == "Q" and b in RULE_KINDS:
        return False
    return True


def name_pattern(name):
    """'FeeAccount' matches 'FeeAccount', 'fee account', 'Fee-accounts' and so on."""
    words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", name).split()
    return re.compile(r"(?<!\w)" + r"[\s_-]*".join(map(re.escape, words)) + r"(?:e?s)?(?!\w)",
                      re.IGNORECASE)


class Docs:
    def __init__(self, root):
        self.root = root
        self.defs = {}          # ID -> (file, line, text of the row's other cells, removed?)
        self.duplicates = []    # (ID, file, line, first file, first line)
        self.mentions = []      # (ID, file, line)
        self.entities = {}      # name -> {"file", "line", "rules": [(ID, line)]}
        self.rule_rows = {}     # BR ID -> its "Applies to" cell
        self.module_rows = []   # (file, line, code, number of features it states)
        self.has_roles = False  # roles.md exists: step 3 has run
        self.roles = {}         # role name in lower case -> (name, file, line)
        self.role_dupes = []    # (name, file, line, first file, first line)
        self.used_by = {}       # feature ID -> (file, line, its "Used by" cell)
        self.matrix = {}        # feature ID -> (file, line, the roles with a ✅ in its row)
        self.matrix_dupes = []  # (feature ID, file, line, first line)
        self.matrix_roles = []  # (name, file, line): the role columns of the permissions tables
        self.moves = []         # (file, line, "Who" cell, feature IDs): the workflows' moves
        self.dropped = set()    # question IDs whose Status is ❌ Dropped
        self.sees_roles = []    # (name, file, line): the role columns of the "Who sees what" table
        self.records = []       # (name, file, line): the rows of the "Who sees what" table

    def files(self):
        for folder, dirs, names in os.walk(self.root):
            rel = os.path.relpath(folder, self.root)
            dirs[:] = sorted(d for d in dirs
                             if os.path.normpath(os.path.join(rel, d)) not in SKIP_DIRS)
            for name in sorted(names):
                if name.endswith(".md") and not name.endswith(".extracted.md"):
                    yield os.path.join(folder, name)

    def read(self):
        self.has_roles = os.path.isfile(os.path.join(self.root, ROLES_FILE))
        for path in self.files():
            rel = os.path.relpath(path, self.root).replace(os.sep, "/")
            with open(path, encoding="utf-8", errors="replace") as handle:
                self.read_file(rel, handle.read().splitlines())

    def read_file(self, rel, lines):
        header = None
        matrix = None           # the role columns, while inside a permissions table
        entity = None
        in_history = False
        for number, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                title = stripped.lstrip("#").strip()
                in_history = title.lower() == "change history"
                header = None
                matrix = None
                entity = None
                if rel.endswith("entities.md") and stripped.startswith("## ") \
                        and title.lower() not in ("summary", "change history"):
                    # "GoodsReceiptNote (GRN)": the name without its short form
                    entity = re.sub(r"\s*\(.*\)\s*$", "", title)
                    self.entities[entity] = {"file": rel, "line": number, "rules": []}
                continue
            if in_history or stripped.startswith(">"):
                continue
            if stripped.startswith("|"):
                if header is None:
                    raw = split_row(stripped)
                    header = [cell.lower() for cell in raw]
                    if rel == ROLES_FILE and header[0] == "feature":
                        matrix = self.role_columns(rel, number, raw, self.matrix_roles)
                    elif rel == ROLES_FILE and header[0] == "record":
                        self.role_columns(rel, number, raw, self.sees_roles)
                elif not is_separator(stripped):
                    cells = split_row(stripped)
                    self.read_row(rel, number, header, cells)
                    if matrix is not None:
                        self.read_permissions(rel, number, matrix, cells)
                continue
            header = None
            matrix = None
            found = ids_in(stripped)
            self.mentions.extend((found_id, rel, number) for found_id in found)
            if entity and re.match(r"[-*]\s*\*\*rules:?\*\*", stripped, re.IGNORECASE):
                self.entities[entity]["rules"].extend((found_id, number) for found_id in found)

    def read_row(self, rel, number, header, cells):
        def column(name):
            index = header.index(name) if name in header else -1
            return clean(cells[index]) if 0 <= index < len(cells) else ""

        if rel == ROLES_FILE and header[0] == "role" and cells:
            name = " ".join(PAREN_RE.sub(" ", clean(cells[0])).split())
            if name and name.lower() in self.roles:
                first = self.roles[name.lower()]
                self.role_dupes.append((name, rel, number, first[1], first[2]))
            elif name:
                self.roles[name.lower()] = (name, rel, number)
        if rel == ROLES_FILE and header[0] == "record" and cells:
            name = " ".join(PAREN_RE.sub(" ", clean(cells[0])).split())
            if name:
                self.records.append((name, rel, number))
        if rel.startswith("workflows/") and "who" in header and "feature" in header:
            self.moves.append((rel, number, column("who"),
                               [found for found in ids_in(column("feature")) if kind(found) == "F"]))
        kept = [cell for index, cell in enumerate(cells)
                if not (header[index] if index < len(header) else "").startswith(SKIP_COLUMNS)]
        if "code" in header and "features" in header:
            code, count = column("code"), column("features")
            if re.fullmatch(r"[A-Z]{3}", code) and count.isdigit():
                self.module_rows.append((rel, number, code, int(count)))
        item = clean(cells[0]) if header[0] == "id" and cells else ""
        if not ID_RE.fullmatch(item):
            self.mentions.extend((found_id, rel, number) for found_id in ids_in(" | ".join(kept)))
            return
        text = " | ".join(kept[1:])
        if item in self.defs:
            first = self.defs[item]
            self.duplicates.append((item, rel, number, first[0], first[1]))
        else:
            dropped = kind(item) == "Q" and "status" in header and "❌" in column("status")
            if dropped:
                self.dropped.add(item)
            self.defs[item] = (rel, number, text, "~~" in cells[0] or dropped)
            if kind(item) == "BR" and "applies to" in header:
                self.rule_rows[item] = column("applies to")
            if kind(item) == "F" and "used by" in header:
                self.used_by[item] = (rel, number, column("used by"))
        self.mentions.extend((found_id, rel, number) for found_id in ids_in(text))

    def role_columns(self, rel, number, raw, found):
        """The role columns of a permissions or "Who sees what" table: the ones after the first,
        up to "Scope" or "Source". Each is added to found, to check that it is a role."""
        columns = []
        for index, cell in enumerate(raw[1:], 1):
            name = clean(cell)
            if name.lower() in ("scope", "source"):
                break
            columns.append((index, name))
            found.append((name, rel, number))
        return columns

    def read_permissions(self, rel, number, columns, cells):
        features = [found for found in ids_in(clean(cells[0])) if kind(found) == "F"] if cells else []
        if not features:
            return
        allowed = [name for index, name in columns if index < len(cells) and "✅" in cells[index]]
        if features[0] in self.matrix:
            self.matrix_dupes.append((features[0], rel, number, self.matrix[features[0]][1]))
        else:
            self.matrix[features[0]] = (rel, number, allowed)


def check(root):
    docs = Docs(root)
    docs.read()
    problems = []
    for item, rel, number, first_rel, first_line in docs.duplicates:
        problems.append((rel, number, "DUPLICATE",
                         "%s is defined twice (also in %s:%d)" % (item, first_rel, first_line)))
    seen = set()
    for item, rel, number in docs.mentions:
        if (item, rel, number) in seen:
            continue
        if item not in docs.defs:
            seen.add((item, rel, number))
            problems.append((rel, number, "UNKNOWN", "%s is named here but defined nowhere" % item))
        elif item in docs.dropped and rel != docs.defs[item][0]:
            seen.add((item, rel, number))
            problems.append((rel, number, "DROPPED",
                             "%s was dropped (%s:%d), but it is still named here: name the question "
                             "it went to" % (item, docs.defs[item][0], docs.defs[item][1])))
    for item, (rel, number, text, removed) in sorted(docs.defs.items()):
        if removed:
            continue
        for other in sorted(set(ids_in(text))):
            if other == item or other not in docs.defs or not needs_link_back(item, other):
                continue
            o_rel, o_line, o_text, o_removed = docs.defs[other]
            if not o_removed and item not in ids_in(o_text):
                problems.append((rel, number, "ONE-WAY",
                                 "%s names %s, but %s (%s:%d) doesn't name %s"
                                 % (item, other, other, o_rel, o_line, item)))
    patterns = {name: name_pattern(name) for name in docs.entities}
    for name, info in sorted(docs.entities.items()):
        for rule, line in info["rules"]:
            if kind(rule) != "BR" or rule not in docs.rule_rows or docs.defs[rule][3]:
                continue
            if not patterns[name].search(docs.rule_rows[rule]):
                problems.append((info["file"], line, "ENTITY",
                                 "%s lists %s, but %s's Applies to (%s:%d) doesn't name %s"
                                 % (name, rule, rule, docs.defs[rule][0], docs.defs[rule][1], name)))
    longest_first = sorted(docs.entities, key=len, reverse=True)
    for rule, cell in sorted(docs.rule_rows.items()):
        if docs.defs[rule][3]:
            continue
        rest = cell
        for name in longest_first:
            if not patterns[name].search(rest):
                continue
            rest = patterns[name].sub(" ", rest)
            info = docs.entities[name]
            if rule not in [listed for listed, _ in info["rules"]]:
                problems.append((docs.defs[rule][0], docs.defs[rule][1], "ENTITY",
                                 "%s applies to %s, but %s's Rules line (%s:%d) doesn't list %s"
                                 % (rule, name, name, info["file"], info["line"], rule)))
    for rel, number, code, count in docs.module_rows:
        listed = sum(1 for item, data in docs.defs.items()
                     if item.startswith("F-%s-" % code) and not data[3])
        if listed != count:
            problems.append((rel, number, "COUNT",
                             "module %s says %d features, but %d are listed (not counting removed ones)"
                             % (code, count, listed)))
    if docs.has_roles:
        problems.extend(check_roles(docs))
    return docs, problems


def check_roles(docs):
    """The ROLE, MATRIX, MOVE and SEES checks, once step 3 has written roles.md."""
    problems = []
    known = set(docs.roles) | {SYSTEM}
    for name, rel, number, first_rel, first_line in docs.role_dupes:
        problems.append((rel, number, "DUPLICATE",
                         "role %s is defined twice (also in %s:%d)" % (name, first_rel, first_line)))
    for name, rel, number in docs.matrix_roles:
        if name.lower() not in docs.roles:
            problems.append((rel, number, "ROLE",
                             "the permissions table has a column %s, but the Roles table doesn't define it"
                             % name))
    for name, rel, number in docs.sees_roles:
        if name.lower() not in docs.roles:
            problems.append((rel, number, "ROLE",
                             "the Who sees what table has a column %s, but the Roles table doesn't define it"
                             % name))
    if docs.entities:
        patterns = [name_pattern(entity) for entity in docs.entities]
        for name, rel, number in docs.records:
            if not any(pattern.fullmatch(name) for pattern in patterns):
                problems.append((rel, number, "SEES",
                                 "the Who sees what table has a row %s, but entities.md doesn't define it"
                                 % name))
    for feature, (rel, number, cell) in sorted(docs.used_by.items()):
        if docs.defs[feature][3]:
            continue
        for name in role_names(cell):
            if name.lower() not in known:
                problems.append((rel, number, "ROLE",
                                 "%s's Used by names %s, but %s doesn't define it"
                                 % (feature, name, ROLES_FILE)))
    for rel, number, who, _ in docs.moves:
        for name in role_names(who):
            if name.lower() not in known:
                problems.append((rel, number, "ROLE",
                                 "Who names %s, but %s doesn't define it" % (name, ROLES_FILE)))
    for feature, rel, number, first_line in docs.matrix_dupes:
        problems.append((rel, number, "MATRIX",
                         "%s has a second row in the permissions tables (the first is on line %d)"
                         % (feature, first_line)))
    for feature, (rel, number, _, removed) in sorted(docs.defs.items()):
        if kind(feature) != "F" or removed:
            continue
        if feature not in docs.matrix:
            problems.append((rel, number, "MATRIX",
                             "%s has no row in the permissions tables of %s" % (feature, ROLES_FILE)))
            continue
        m_rel, m_line, allowed = docs.matrix[feature]
        if feature in docs.used_by:
            u_rel, u_line, cell = docs.used_by[feature]
            used = [name for name in role_names(cell) if name.lower() != SYSTEM]
            if {name.lower() for name in used} != {name.lower() for name in allowed}:
                problems.append((m_rel, m_line, "MATRIX",
                                 "%s: the permissions table allows %s, but its Used by (%s:%d) says %s"
                                 % (feature, names_text(allowed), u_rel, u_line, names_text(used))))
    for rel, number, who, features in docs.moves:
        makers = [name for name in role_names(who) if name.lower() in docs.roles]
        for feature in features:
            if feature not in docs.matrix:
                continue
            allowed = {name.lower() for name in docs.matrix[feature][2]}
            for name in makers:
                if name.lower() not in allowed:
                    problems.append((rel, number, "MOVE",
                                     "%s makes this move with %s, but the permissions table "
                                     "doesn't let %s use it" % (name, feature, name)))
    return problems


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if len(argv) > 2:
        print(__doc__)
        return 2
    root = argv[1] if len(argv) == 2 else "docs"
    if not os.path.isdir(root):
        print("ERROR: folder not found: %s" % root)
        return 2
    docs, problems = check(root)
    links = sum(len(set(ids_in(data[2]))) for data in docs.defs.values())
    if not problems:
        print("OK: %d items and %d links checked; every link that needs a link back has one."
              % (len(docs.defs), links))
        return 0
    print("%d problem(s) in %s (%d items, %d links):" % (len(problems), root, len(docs.defs), links))
    for rel, number, label, message in sorted(problems):
        print("%-9s %s:%d  %s" % (label, rel, number, message))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
