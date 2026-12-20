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
  ASSUMED    "Assumed (Q-NN)" written for a question that is still ⏳ Pending:
             an open decision is written "(not decided: Q-NN)"

Once step 3 has written roles.md, it also lists:

  ROLE       a role that a feature's "Used by", a workflow's "Who" or a column
             of the permissions or "Who sees what" tables names, but the Roles
             table doesn't define
  MATRIX     a feature with no row in the permissions tables, or whose "Used by"
             doesn't name exactly the roles that have a ✅ in its row
  MOVE       a workflow move made by a role that may not use the move's feature
  SEES       a row of the "Who sees what" table that names no entity of
             entities.md

Once step 4 has written screens/, it also lists:

  SCREEN     a screen file whose name doesn't start with its ID, whose module
             isn't in modules.md, that has no row in screens/_index.md or a row
             that says other roles, features or status than the file, that
             lacks a Basic Info row, shows a record that isn't an entity, or
             has a button whose feature isn't in its Features; a menu entry for
             a removed screen; a role with no menu
  REACH      a feature that a role may use (✅), but no screen that role can
             open has it; a feature whose roles aren't decided yet (?) that is
             on no screen; a feature only the system does that no screen and
             no row of "Not screens" names
  OPEN       a role that can open a screen but may not see its records, or
             may use none of its features and see none of its records; a
             feature on a screen that none of its roles may use; a button shown
             to a role that can't open the screen or may not use its feature;
             a menu entry for a screen the role can't open
  ROLE       also a role that a screen's "Who can open", a button's "Who sees
             it" or a menu names, but roles.md doesn't define
  NAV        screen A's "Goes to" names screen B, but B's "Comes from" doesn't
             name A (or the other way round)

An item is defined by a row of a table whose first header cell is "ID"
(business rules, legal rules, features, NFRs, open questions). A screen is
defined by its spec, in its own folder (screens/SCR-APT-01-book-appointment/
spec.md; in sam 0.1, its own file screens/SCR-APT-01-book-appointment.md),
whose title starts with its ID ("# SCR-APT-01: Book Appointment"). Anywhere
else, an ID only has to point to an item that exists. A struck-through item,
a question whose Status is "❌ Dropped", and a screen whose Source says
"❌ Removed" are kept as history: their own links need no link back.

Four kinds of link need no link back:
  - between two items of the same kind ("see also": BR-07 -> BR-32)
  - between a business rule and a legal rule
  - from a question to the rule it is about (a rule doesn't list its questions)
  - from a screen to what it uses (features, rules, questions): the REACH
    check covers the features instead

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
SCREENS_DIR = "screens"
SCREENS_INDEX = "screens/_index.md"
SPEC_FILE = "spec.md"  # sam 0.2: each screen's spec, in the screen's own folder
# "SCR-APT-01: Book Appointment", or "~~SCR-APT-03~~: ..." for a removed screen.
SCREEN_TITLE_RE = re.compile(r"(~~)?(SCR-[A-Z]{3}-\d{2,})(?![\w-])")
# "Who can open" words that stand for every role: before login, and once logged in.
EVERYONE = {"anyone", "every role"}
BASIC_INFO = ("Features", "Records", "Who can open", "Status")
DASHES = ("—", "–", "-")
# "Assumed (Q-07)", "Assumed (Q-53, Q-81)": the Source of a guess.
ASSUMED_RE = re.compile(r"\bassumed\s*\(([^)]*)\)", re.IGNORECASE)
# "- Comes from: the menu (Fees)", "- **Goes to:** SCR-FEE-02 ...": a screen's Navigation lines.
NAV_RE = re.compile(r"[-*]?\s*\**\s*(comes from|goes to)\s*:?\s*\**\s*:?", re.IGNORECASE)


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


def cell_of(header, cells, name):
    """The cleaned cell of the column called name, or "" if the row has no such column."""
    index = header.index(name) if name in header else -1
    return clean(cells[index]) if 0 <= index < len(cells) else ""


def is_none(cell):
    """A "Who sees what" cell that says the role sees none of these records."""
    return cell is not None and PAREN_RE.sub(" ", cell).strip() in DASHES


def needs_link_back(item, other):
    """item names other: must other name item too?"""
    a, b = kind(item), kind(other)
    if a == "SCR":
        return False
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
        self.pending = set()    # question IDs whose Status is ⏳ Pending
        self.assumed = []       # (question ID, file, line): each "Assumed (Q-NN)"
        self.sees_roles = []    # (name, file, line): the role columns of the "Who sees what" table
        self.records = []       # (name, file, line, {role in lower case: cell}): its rows
        self.undecided = {}     # feature ID -> the roles with a ? in its permissions row
        self.has_screens = False  # screens/ has files: step 4 has run
        self.has_index = False  # screens/_index.md exists
        self.screens = {}       # screen ID -> {"file", "line", "info", "buttons", "removed"}
        self.untitled = []      # (file, line): screen files whose title has no screen ID
        self.screen_rows = {}   # screen ID -> (file, line, Who can open, features, status): index rows
        self.row_dupes = []     # (screen ID, file, line, first line)
        self.handled = set()    # the features under "Not screens" in the screens index
        self.menus = {}         # role name in lower case -> (name, file, line, [(screen ID, line)])
        self.menus_line = None  # (file, line) of the index's "Menus" heading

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
        sees = None             # the role columns, while inside the "Who sees what" table
        entity = None
        in_history = False
        in_screens = rel.startswith(SCREENS_DIR + "/")
        self.has_screens = self.has_screens or in_screens
        self.has_index = self.has_index or rel == SCREENS_INDEX
        # A screen file: the spec in the screen's own folder, screens/SCR-APT-01-book-appointment/spec.md
        # (sam 0.2), or screens/SCR-APT-01-book-appointment.md (sam 0.1). Not the index.
        inner = rel[len(SCREENS_DIR) + 1:]
        screen = None
        if in_screens and rel != SCREENS_INDEX and (
                "/" not in inner or (inner.count("/") == 1 and inner.endswith("/" + SPEC_FILE))):
            screen = {"file": rel, "line": 1, "id": None, "struck": False, "info": {}, "buttons": [],
                      "comes from": {}, "goes to": {}}
        start = len(self.mentions)
        section = None          # the index's "## ..." section, in lower case
        menu = None             # the role whose menu is being read
        for number, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                level = len(stripped) - len(stripped.lstrip("#"))
                title = stripped.lstrip("#").strip()
                in_history = title.lower() == "change history"
                header = None
                matrix = None
                sees = None
                entity = None
                if rel.endswith("entities.md") and stripped.startswith("## ") \
                        and title.lower() not in ("summary", "change history"):
                    # "GoodsReceiptNote (GRN)": the name without its short form
                    entity = re.sub(r"\s*\(.*\)\s*$", "", title)
                    self.entities[entity] = {"file": rel, "line": number, "rules": []}
                if screen is not None and level == 1 and screen["id"] is None:
                    match = SCREEN_TITLE_RE.match(title)
                    if match:
                        screen.update(id=match.group(2), line=number, struck=bool(match.group(1)))
                if rel == SCREENS_INDEX and level == 2:
                    section, menu = title.lower(), None
                    if section == "menus":
                        self.menus_line = (rel, number)
                elif rel == SCREENS_INDEX and level == 3 and section == "menus":
                    name = " ".join(PAREN_RE.sub(" ", clean(title)).split())
                    menu = name.lower()
                    self.menus.setdefault(menu, (name, rel, number, []))
                continue
            if in_history or stripped.startswith(">"):
                continue
            for match in ASSUMED_RE.finditer(stripped):
                self.assumed.extend((found, rel, number) for found in ids_in(match.group(1))
                                    if kind(found) == "Q")
            if stripped.startswith("|"):
                if header is None:
                    raw = split_row(stripped)
                    header = [cell.lower() for cell in raw]
                    if rel == ROLES_FILE and header[0] == "feature":
                        matrix = self.role_columns(rel, number, raw, self.matrix_roles)
                    elif rel == ROLES_FILE and header[0] == "record":
                        sees = self.role_columns(rel, number, raw, self.sees_roles)
                elif not is_separator(stripped):
                    cells = split_row(stripped)
                    self.read_row(rel, number, header, cells)
                    if matrix is not None:
                        self.read_permissions(rel, number, matrix, cells)
                    if sees is not None:
                        self.read_sees(rel, number, sees, cells)
                    if screen is not None:
                        self.read_screen_row(screen, number, header, cells)
                    if rel == SCREENS_INDEX:
                        self.read_index_row(rel, number, header, cells)
                continue
            header = None
            matrix = None
            sees = None
            found = ids_in(stripped)
            self.mentions.extend((found_id, rel, number) for found_id in found)
            if entity and re.match(r"[-*]\s*\*\*rules:?\*\*", stripped, re.IGNORECASE):
                self.entities[entity]["rules"].extend((found_id, number) for found_id in found)
            if menu is not None:
                self.menus[menu][3].extend((found_id, number) for found_id in found
                                           if kind(found_id) == "SCR")
            nav = NAV_RE.match(stripped) if screen is not None else None
            if nav:
                links = screen[nav.group(1).lower()]
                for found_id in found:
                    if kind(found_id) == "SCR":
                        links.setdefault(found_id, number)
        if screen is not None:
            self.define_screen(screen, start)

    def define_screen(self, screen, start):
        """A screen file defines its screen; its text is every ID the file names."""
        if screen["id"] is None:
            self.untitled.append((screen["file"], 1))
            return
        item, rel, number = screen["id"], screen["file"], screen["line"]
        info = screen["info"]
        screen["removed"] = screen["struck"] or any(
            "❌" in info.get(name, ("", 0))[0] for name in ("source", "status"))
        if item in self.defs:
            first = self.defs[item]
            self.duplicates.append((item, rel, number, first[0], first[1]))
            return
        text = " ".join(found_id for found_id, _, _ in self.mentions[start:])
        self.defs[item] = (rel, number, text, screen["removed"])
        self.screens[item] = screen

    def read_screen_row(self, screen, number, header, cells):
        """A row of a screen file's Basic Info table (Item | Value) or Buttons table."""
        if header[:2] == ["item", "value"] and len(cells) >= 2:
            screen["info"].setdefault(clean(cells[0]).lower(), (cells[1], number))
        elif "button" in header and "feature" in header:
            features = [found for found in ids_in(cell_of(header, cells, "feature")) if kind(found) == "F"]
            screen["buttons"].append((number, cell_of(header, cells, "button"),
                                      cell_of(header, cells, "who sees it"), features))

    def read_index_row(self, rel, number, header, cells):
        """A row of the screens index: a screen, or a thing that isn't a screen."""
        if header[0] == "screen" and cells:
            item = clean(cells[0])
            if not SCREEN_TITLE_RE.fullmatch(item):
                return
            if item in self.screen_rows:
                self.row_dupes.append((item, rel, number, self.screen_rows[item][1]))
                return
            features = [found for found in ids_in(cell_of(header, cells, "features")) if kind(found) == "F"]
            self.screen_rows[item] = (rel, number, cell_of(header, cells, "who can open"), features,
                                      cell_of(header, cells, "status"))
        elif header[0] == "what" and "features" in header:
            self.handled.update(found for found in ids_in(cell_of(header, cells, "features"))
                                if kind(found) == "F")

    def read_sees(self, rel, number, columns, cells):
        """A row of the "Who sees what" table: the record, and each role's cell."""
        name = " ".join(PAREN_RE.sub(" ", clean(cells[0])).split()) if cells else ""
        if name:
            self.records.append((name, rel, number, {role.lower(): clean(cells[index])
                                                     for index, role in columns if index < len(cells)}))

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
            elif kind(item) == "Q" and "status" in header and "⏳" in column("status"):
                self.pending.add(item)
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
        undecided = [name for index, name in columns if index < len(cells) and "?" in cells[index]]
        if features[0] in self.matrix:
            self.matrix_dupes.append((features[0], rel, number, self.matrix[features[0]][1]))
        else:
            self.matrix[features[0]] = (rel, number, allowed)
            self.undecided[features[0]] = undecided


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
            if kind(item) == "SCR":
                message = "%s is named here, but the screens folder has no file for it" % item
            else:
                message = "%s is named here but defined nowhere" % item
            problems.append((rel, number, "UNKNOWN", message))
        elif item in docs.dropped and rel != docs.defs[item][0]:
            seen.add((item, rel, number))
            problems.append((rel, number, "DROPPED",
                             "%s was dropped (%s:%d), but it is still named here: name the question "
                             "it went to" % (item, docs.defs[item][0], docs.defs[item][1])))
    for item, rel, number in docs.assumed:
        if item in docs.pending:
            problems.append((rel, number, "ASSUMED",
                             "Assumed (%s) is written here, but %s is still ⏳ Pending: write "
                             "(not decided: %s)" % (item, item, item)))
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
    if docs.has_screens:
        problems.extend(check_screens(docs))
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
        for name, rel, number, _ in docs.records:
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
                                 "Who names %s, but %s doesn't define it (notes go in brackets)"
                                 % (name, ROLES_FILE)))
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


def names_of(cell):
    """The names in a cell, in lower case: 'Accountant, Director (not decided: Q-04)' -> {...}."""
    return {name.lower() for name in role_names(cell)}


def info_value(screen, label):
    """The cleaned value of a row of a screen's Basic Info table ("" if it has no such row)."""
    return clean(screen["info"].get(label, ("", 0))[0])


def info_line(screen, label):
    """The line of a row of a screen's Basic Info table (the title's line if it has no such row)."""
    return screen["info"].get(label, ("", screen["line"]))[1]


def check_screens(docs):
    """The SCREEN, NAV, REACH, OPEN and ROLE checks of the screens, once step 4 has written screens/."""
    problems = []
    for rel, number in docs.untitled:
        problems.append((rel, number, "SCREEN",
                         "the title doesn't start with a screen ID: # SCR-<MODULE>-<NN>: <name>"))
    for item, rel, number, first_line in docs.row_dupes:
        problems.append((rel, number, "SCREEN", "%s has a second row in the screens index "
                                                "(the first is on line %d)" % (item, first_line)))
    modules = {code for _, _, code, _ in docs.module_rows}
    entities = [name_pattern(name) for name in docs.entities]
    live = {}
    for item, screen in sorted(docs.screens.items()):
        rel, number, info = screen["file"], screen["line"], screen["info"]
        parts = rel.split("/")
        in_folder = parts[-1] == SPEC_FILE and len(parts) == 3
        name = parts[-2] if in_folder else parts[-1]
        if name not in (item, item + ".md") and not name.startswith(item + "-"):
            problems.append((rel, number, "SCREEN", "the %s name should start with the screen's ID, %s"
                             % ("folder" if in_folder else "file", item)))
        code = item.split("-")[1]
        if modules and code not in modules:
            problems.append((rel, number, "SCREEN", "%s: modules.md has no module %s" % (item, code)))
        if screen["removed"]:
            continue
        live[item] = screen
        screen["features"] = [found for found in ids_in(info_value(screen, "features")) if kind(found) == "F"]
        screen["records"] = role_names(info_value(screen, "records"))
        screen["who"] = info_value(screen, "who can open")
        missing = [label for label in BASIC_INFO if label.lower() not in info]
        if missing:
            problems.append((rel, number, "SCREEN", "%s's Basic Info has no row for %s"
                             % (item, ", ".join(missing))))
        for feature in screen["features"]:
            if feature in docs.defs and docs.defs[feature][3]:
                problems.append((rel, info_line(screen, "features"), "SCREEN",
                                 "%s is on %s, but it was removed" % (feature, item)))
        for record in screen["records"] if entities else []:
            if not any(pattern.fullmatch(record) for pattern in entities):
                problems.append((rel, info_line(screen, "records"), "SCREEN",
                                 "%s shows %s, but entities.md doesn't define it" % (item, record)))
        for line, button, _, features in screen["buttons"]:
            for feature in features:
                if feature not in screen["features"]:
                    problems.append((rel, line, "SCREEN", "the %s button uses %s, which isn't in "
                                                          "%s's Features" % (button, feature, item)))
        row = docs.screen_rows.get(item)
        if row is None:
            problems.append((rel, number, "SCREEN", "%s has no row in %s" % (item, SCREENS_INDEX)))
            continue
        r_rel, r_line, r_who, r_features, r_status = row
        differ = [label for label, same in (
            ("Who can open", names_of(r_who) == names_of(screen["who"])),
            ("Features", set(r_features) == set(screen["features"])),
            ("Status", r_status.split() == info_value(screen, "status").split())) if not same]
        if differ:
            problems.append((r_rel, r_line, "SCREEN", "%s: this row and its file (%s:%d) differ in %s"
                             % (item, rel, number, ", ".join(differ))))
    for item, screen in sorted(live.items()):
        for here, there in (("goes to", "comes from"), ("comes from", "goes to")):
            for other, line in sorted(screen[here].items()):
                if other == item or other not in live or item in live[other][there]:
                    continue
                problems.append((screen["file"], line, "NAV", "%s's %s names %s, but %s's %s (%s) "
                                 "doesn't name %s" % (item, here.capitalize(), other, other,
                                                      there.capitalize(), live[other]["file"], item)))
    for name, rel, number, entries in [docs.menus[key] for key in sorted(docs.menus)]:
        for item, line in entries:
            if item in docs.screens and docs.screens[item]["removed"]:
                problems.append((rel, line, "SCREEN", "%s's menu has %s, which was removed" % (name, item)))
    if docs.has_roles:
        problems.extend(check_screen_roles(docs, live))
    return problems


def check_screen_roles(docs, live):
    """REACH, OPEN and ROLE: the screens against roles.md (who may do and see what)."""
    problems = []
    all_roles = set(docs.roles)
    allowed = {feature: {name.lower() for name in data[2]} for feature, data in docs.matrix.items()}
    maybe = {feature: roles | {name.lower() for name in docs.undecided.get(feature, [])}
             for feature, roles in allowed.items()}
    sees = [(name_pattern(name), cells) for name, _, _, cells in docs.records]

    def show(role):
        return docs.roles[role][0] if role in docs.roles else role

    def sees_cell(record, role):
        for pattern, cells in sees:
            if pattern.fullmatch(record):
                return cells.get(role)
        return None             # not in "Who sees what": a short list that every role may see

    reach = {}                  # feature -> the roles that can open a screen that has it
    for item, screen in sorted(live.items()):
        rel = screen["file"]

        def at(label, screen=screen):
            return info_line(screen, label)

        names = {name.lower(): name for name in role_names(screen["who"])}
        for low, name in sorted(names.items()):
            if low not in all_roles and low not in EVERYONE:
                problems.append((rel, at("who can open"), "ROLE", "%s's Who can open names %s, but %s "
                                                                  "doesn't define it" % (item, name, ROLES_FILE)))
        everyone = bool(set(names) & EVERYONE)
        openers = set(all_roles) if everyone else set(names) & all_roles
        screen["openers"] = openers
        for feature in screen["features"]:
            reach.setdefault(feature, set()).update(openers)
            if feature in maybe and not maybe[feature] & openers:
                problems.append((rel, at("features"), "OPEN", "%s is on %s, but none of the roles that "
                                                              "can open it may use it" % (feature, item)))
        for role in [] if everyone else sorted(openers):
            hidden = [record for record in screen["records"] if is_none(sees_cell(record, role))]
            for record in hidden:
                problems.append((rel, at("records"), "OPEN", "%s can open %s, which shows %s, but Who sees "
                                                             "what gives %s — for it"
                                 % (show(role), item, record, show(role))))
            uses = any(role in maybe.get(feature, ()) for feature in screen["features"])
            if not hidden and not uses and not screen["records"]:
                problems.append((rel, at("who can open"), "OPEN", "%s can open %s, but may use none of its "
                                                                  "features and see none of its records"
                                 % (show(role), item)))
        for line, button, who, features in screen["buttons"]:
            seen_by = {name.lower(): name for name in role_names(who)}
            roles = openers if set(seen_by) & EVERYONE else set(seen_by)
            for role in sorted(roles):
                if role not in all_roles:
                    problems.append((rel, line, "ROLE", "the %s button's Who sees it names %s, but %s "
                                                        "doesn't define it"
                                     % (button, seen_by.get(role, role), ROLES_FILE)))
                    continue
                if role not in openers:
                    problems.append((rel, line, "OPEN", "%s sees the %s button, but can't open %s"
                                     % (show(role), button, item)))
                for feature in features:
                    if feature in maybe and role not in maybe[feature]:
                        problems.append((rel, line, "OPEN", "%s sees the %s button (%s), but the permissions "
                                                            "table doesn't let %s use it"
                                         % (show(role), button, feature, show(role))))
    named = set()               # every ID that a screen file names
    for item in live:
        named.update(docs.defs[item][2].split())
    for feature, (rel, number, _, removed) in sorted(docs.defs.items()):
        if kind(feature) != "F" or removed or feature in docs.handled or feature not in allowed:
            continue
        if allowed[feature]:
            missing = sorted(allowed[feature] - reach.get(feature, set()))
            if missing:
                problems.append((rel, number, "REACH", "%s: %s may use it, but no screen they can open "
                                                       "has it, and it isn't under Not screens"
                                 % (feature, ", ".join(show(role) for role in missing))))
        elif maybe[feature]:
            if feature not in reach:
                problems.append((rel, number, "REACH", "%s is on no screen and isn't under Not screens "
                                                       "(who may use it isn't decided yet)" % feature))
        elif feature not in named:
            problems.append((rel, number, "REACH", "%s is done by the system, but no screen and no row "
                                                   "of Not screens names it" % feature))
    if not docs.has_index:
        return problems
    for low in sorted(docs.menus):
        name, rel, number, entries = docs.menus[low]
        if low not in all_roles:
            problems.append((rel, number, "ROLE", "the menu %s is for a role that %s doesn't define"
                             % (name, ROLES_FILE)))
            continue
        for item, line in entries:
            if item in live and low not in live[item]["openers"]:
                problems.append((rel, line, "OPEN", "%s's menu has %s, but %s can't open it"
                                 % (name, item, name)))
    where = docs.menus_line or (SCREENS_INDEX, 1)
    for low in sorted(all_roles - set(docs.menus)):
        problems.append((where[0], where[1], "SCREEN", "%s has no menu: add a \"### %s\" section under "
                                                       "Menus" % (show(low), show(low))))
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
