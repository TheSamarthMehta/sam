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

An item is defined by a row of a table whose first header cell is "ID"
(business rules, legal rules, features, NFRs, open questions). Anywhere else,
an ID only has to point to an item that exists.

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

    def files(self):
        for folder, dirs, names in os.walk(self.root):
            rel = os.path.relpath(folder, self.root)
            dirs[:] = sorted(d for d in dirs
                             if os.path.normpath(os.path.join(rel, d)) not in SKIP_DIRS)
            for name in sorted(names):
                if name.endswith(".md") and not name.endswith(".extracted.md"):
                    yield os.path.join(folder, name)

    def read(self):
        for path in self.files():
            rel = os.path.relpath(path, self.root).replace(os.sep, "/")
            with open(path, encoding="utf-8", errors="replace") as handle:
                self.read_file(rel, handle.read().splitlines())

    def read_file(self, rel, lines):
        header = None
        entity = None
        in_history = False
        for number, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                title = stripped.lstrip("#").strip()
                in_history = title.lower() == "change history"
                header = None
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
                    header = [cell.lower() for cell in split_row(stripped)]
                elif not is_separator(stripped):
                    self.read_row(rel, number, header, split_row(stripped))
                continue
            header = None
            found = ids_in(stripped)
            self.mentions.extend((found_id, rel, number) for found_id in found)
            if entity and re.match(r"[-*]\s*\*\*rules:?\*\*", stripped, re.IGNORECASE):
                self.entities[entity]["rules"].extend((found_id, number) for found_id in found)

    def read_row(self, rel, number, header, cells):
        def column(name):
            index = header.index(name) if name in header else -1
            return clean(cells[index]) if 0 <= index < len(cells) else ""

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
            self.defs[item] = (rel, number, text, "~~" in cells[0])
            if kind(item) == "BR" and "applies to" in header:
                self.rule_rows[item] = column("applies to")
        self.mentions.extend((found_id, rel, number) for found_id in ids_in(text))


def check(root):
    docs = Docs(root)
    docs.read()
    problems = []
    for item, rel, number, first_rel, first_line in docs.duplicates:
        problems.append((rel, number, "DUPLICATE",
                         "%s is defined twice (also in %s:%d)" % (item, first_rel, first_line)))
    seen = set()
    for item, rel, number in docs.mentions:
        if item not in docs.defs and (item, rel, number) not in seen:
            seen.add((item, rel, number))
            problems.append((rel, number, "UNKNOWN", "%s is named here but defined nowhere" % item))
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
    return docs, problems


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
