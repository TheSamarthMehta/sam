#!/usr/bin/env python3
"""Convert a Word .docx file to Markdown, using only Python's standard library.

Usage:
    python docx_to_md.py <input.docx> <output.md>

Keeps:
  - headings and list items with their automatic numbers ("4.2", "FR-3")
  - tables (cells merged downwards are filled in on every row)
  - footnotes, endnotes and reviewer comments
  - pictures: saved in a ".media" folder next to the output, and linked
  - text in text boxes (once)
Marks embedded objects (an Excel sheet or Visio drawing pasted in).
Skips the table of contents, headers and footers, hidden text, deleted or
moved-away text (tracked changes), and the spare copies Word keeps of shapes.

Exit codes: 0 OK, 1 wrong usage, 2 the file can't be converted.
Part of sam (Spec -> Approve -> Make).
"""

import datetime
import os
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
STRICT_W_NS = "http://purl.oclc.org/ooxml/wordprocessingml/main"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
V_NS = "urn:schemas-microsoft-com:vml"
O_NS = "urn:schemas-microsoft-com:office:office"
PKG_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship"
OLE_SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff",
                    ".emf", ".wmf", ".svg")


def w(tag):
    return "{%s}%s" % (W_NS, tag)


VAL = w("val")
MC_FALLBACK = "{%s}Fallback" % MC_NS
DOC_PR = "{%s}docPr" % WP_NS
A_BLIP = "{%s}blip" % A_NS
A_GRAPHIC_DATA = "{%s}graphicData" % A_NS
V_IMAGEDATA = "{%s}imagedata" % V_NS
O_OLEOBJECT = "{%s}OLEObject" % O_NS
R_EMBED = "{%s}embed" % R_NS
R_ID = "{%s}id" % R_NS


def to_int(value, default):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def load_xml(zf, name):
    try:
        data = zf.read(name)
    except KeyError:
        return None
    return ET.fromstring(data)


def children(el, tag):
    """Direct children with this tag, looking through w:sdt and w:customXml wrappers."""
    for child in el:
        if child.tag == tag:
            yield child
        elif child.tag == w("sdt"):
            content = child.find(w("sdtContent"))
            if content is not None:
                yield from children(content, tag)
        elif child.tag == w("customXml"):
            yield from children(child, tag)


def is_hidden_run(run):
    rpr = run.find(w("rPr"))
    if rpr is None:
        return False
    vanish = rpr.find(w("vanish"))
    return vanish is not None and vanish.get(VAL) not in ("0", "false", "off")


# ---------------------------------------------------------------- numbers --

def to_letters(n):
    out = ""
    while n > 0:
        n, rest = divmod(n - 1, 26)
        out = chr(65 + rest) + out
    return out


def to_roman(n):
    table = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
             (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
             (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for value, letters in table:
        while n >= value:
            out += letters
            n -= value
    return out


def format_number(n, fmt):
    if fmt == "decimalZero":
        return "%02d" % n
    if fmt == "lowerLetter":
        return to_letters(n).lower()
    if fmt == "upperLetter":
        return to_letters(n)
    if fmt == "lowerRoman":
        return to_roman(n).lower()
    if fmt == "upperRoman":
        return to_roman(n)
    return str(n)


# ----------------------------------------------------------------- styles --

class Styles:
    """Style names, list links and outline levels from word/styles.xml."""

    def __init__(self, root):
        self.by_id = {}
        if root is None:
            return
        for style in root.iter(w("style")):
            style_id = style.get(w("styleId"))
            name_el = style.find(w("name"))
            based_el = style.find(w("basedOn"))
            info = {
                "name": ((name_el.get(VAL) if name_el is not None else style_id) or "").lower(),
                "based_on": based_el.get(VAL) if based_el is not None else None,
                "num_id": None,
                "ilvl": None,
                "outline": None,
            }
            ppr = style.find(w("pPr"))
            if ppr is not None:
                numpr = ppr.find(w("numPr"))
                if numpr is not None:
                    num_el = numpr.find(w("numId"))
                    lvl_el = numpr.find(w("ilvl"))
                    info["num_id"] = num_el.get(VAL) if num_el is not None else None
                    info["ilvl"] = to_int(lvl_el.get(VAL), None) if lvl_el is not None else None
                outline_el = ppr.find(w("outlineLvl"))
                if outline_el is not None:
                    info["outline"] = to_int(outline_el.get(VAL), None)
            self.by_id[style_id] = info

    def chain(self, style_id):
        """The style and the styles it is based on, nearest first."""
        seen = set()
        while style_id and style_id in self.by_id and style_id not in seen:
            seen.add(style_id)
            yield style_id, self.by_id[style_id]
            style_id = self.by_id[style_id]["based_on"]

    def name(self, style_id):
        info = self.by_id.get(style_id)
        return info["name"] if info else ""

    def heading_level(self, style_id):
        for _, info in self.chain(style_id):
            match = re.match(r"heading\s*(\d)$", info["name"])
            if match:
                return int(match.group(1))
            if info["name"] == "title":
                return 1
            if info["outline"] is not None and 0 <= info["outline"] < 9:
                return info["outline"] + 1
        return None


# -------------------------------------------------------------- numbering --

class Numbering:
    """Works out list and heading numbers the way Word shows them."""

    def __init__(self, root):
        self.num_to_abstract = {}
        self.start_overrides = {}
        self.levels = {}
        self.restart = {}
        self.style_levels = {}
        self.counters = {}
        self.used_overrides = set()
        if root is None:
            return
        defined_by, uses = {}, {}
        for abstract in root.findall(w("abstractNum")):
            abstract_id = abstract.get(w("abstractNumId"))
            levels = {}
            for lvl in abstract.findall(w("lvl")):
                ilvl = to_int(lvl.get(w("ilvl")), None)
                if ilvl is None or not 0 <= ilvl <= 8:
                    continue
                start_el = lvl.find(w("start"))
                fmt_el = lvl.find(w("numFmt"))
                text_el = lvl.find(w("lvlText"))
                style_el = lvl.find(w("pStyle"))
                restart_el = lvl.find(w("lvlRestart"))
                levels[ilvl] = {
                    "start": to_int(start_el.get(VAL), 1) if start_el is not None else 1,
                    "fmt": (fmt_el.get(VAL) if fmt_el is not None else None) or "decimal",
                    "text": (text_el.get(VAL) if text_el is not None else None) or "",
                }
                if style_el is not None:
                    self.style_levels[(abstract_id, style_el.get(VAL))] = ilvl
                if restart_el is not None:
                    self.restart[(abstract_id, ilvl)] = to_int(restart_el.get(VAL), None)
            self.levels[abstract_id] = levels
            link = abstract.find(w("styleLink"))
            if link is not None:
                defined_by[link.get(VAL)] = abstract_id
            link = abstract.find(w("numStyleLink"))
            if link is not None:
                uses[abstract_id] = link.get(VAL)
        for num in root.findall(w("num")):
            num_id = num.get(w("numId"))
            abstract_el = num.find(w("abstractNumId"))
            if abstract_el is not None:
                self.num_to_abstract[num_id] = abstract_el.get(VAL)
            for override in num.findall(w("lvlOverride")):
                start_el = override.find(w("startOverride"))
                ilvl = to_int(override.get(w("ilvl")), None)
                if start_el is not None and ilvl is not None:
                    self.start_overrides[(num_id, ilvl)] = to_int(start_el.get(VAL), 1)
        # A list that points to a list style uses the list that defines that style.
        for num_id, abstract_id in list(self.num_to_abstract.items()):
            if uses.get(abstract_id) in defined_by:
                self.num_to_abstract[num_id] = defined_by[uses[abstract_id]]

    def level_for_style(self, num_id, style_id):
        return self.style_levels.get((self.num_to_abstract.get(num_id), style_id))

    def next_label(self, num_id, ilvl):
        """Advance the counter. Returns (label, is_bullet)."""
        abstract_id = self.num_to_abstract.get(num_id)
        levels = self.levels.get(abstract_id)
        if not levels or ilvl not in levels:
            return None, False
        counters = self.counters.setdefault(abstract_id, [None] * 9)
        key = (num_id, ilvl)
        if key in self.start_overrides and key not in self.used_overrides:
            counters[ilvl] = self.start_overrides[key]
            self.used_overrides.add(key)
        elif counters[ilvl] is None:
            counters[ilvl] = self.start_overrides.get(key, levels[ilvl]["start"])
        else:
            counters[ilvl] += 1
        for deeper in range(ilvl + 1, 9):
            restart = self.restart.get((abstract_id, deeper))
            if restart is None or (restart != 0 and ilvl < restart):
                counters[deeper] = None
        fmt = levels[ilvl]["fmt"]
        if fmt == "bullet":
            return None, True
        if fmt == "none":
            return None, False

        def fill(match):
            level = int(match.group(1)) - 1
            if level not in levels:
                return ""
            value = counters[level] if counters[level] is not None else levels[level]["start"]
            return format_number(value, levels[level]["fmt"])

        label = re.sub(r"%(\d)", fill, levels[ilvl]["text"]).strip()
        return (label or None), False


# --------------------------------------------------------------- document --

class Converter:
    def __init__(self, zf, styles, numbering, media_dir=None):
        self.zf = zf
        self.styles = styles
        self.numbering = numbering
        self.media_dir = media_dir
        self.rels = {}
        self.saved_media = {}
        self.notes_used = []
        self.comments_used = []
        self.stats = {"headings": 0, "paragraphs": 0, "tables": 0, "images": 0,
                      "objects": 0, "tracked": 0}
        rels = load_xml(zf, "word/_rels/document.xml.rels") if zf is not None else None
        if rels is not None:
            for rel in rels:
                if rel.tag != PKG_REL or rel.get("TargetMode") == "External":
                    continue
                target = rel.get("Target") or ""
                if target.startswith("/"):
                    path = target.lstrip("/")
                else:
                    path = posixpath.normpath(posixpath.join("word", target))
                self.rels[rel.get("Id")] = path

    # ---- pictures and objects

    def save_media(self, rel_id):
        name = self.rels.get(rel_id)
        if not name or not self.media_dir or not name.lower().endswith(IMAGE_EXTENSIONS):
            return None
        if name in self.saved_media:
            return self.saved_media[name]
        try:
            data = self.zf.read(name)
        except KeyError:
            return None
        os.makedirs(self.media_dir, exist_ok=True)
        filename = posixpath.basename(name)
        with open(os.path.join(self.media_dir, filename), "wb") as handle:
            handle.write(data)
        link = "%s/%s" % (os.path.basename(self.media_dir), filename)
        self.saved_media[name] = link
        return link

    def text_box_lines(self, el):
        lines = []
        for box in el.iter(w("txbxContent")):
            for p in children(box, w("p")):
                text = self.paragraph_text(p)
                if text:
                    lines.append(text)
        return lines

    def drawing(self, el):
        doc_pr = el.find(".//" + DOC_PR)
        description = ""
        if doc_pr is not None:
            description = (doc_pr.get("descr") or doc_pr.get("title") or "").strip()
        blip = el.find(".//" + A_BLIP)
        boxes = self.text_box_lines(el)
        out = " "
        if blip is not None:
            self.stats["images"] += 1
            label = "[image: %s]" % description if description else "[image]"
            link = self.save_media(blip.get(R_EMBED))
            out = " %s(<%s>) " % (label, link) if link else " %s " % label
        elif not boxes:
            graphic = el.find(".//" + A_GRAPHIC_DATA)
            uri = (graphic.get("uri") if graphic is not None else "") or ""
            kind = "chart" if "chart" in uri else ("diagram" if "diagram" in uri else "image")
            self.stats["images"] += 1
            out = " [%s: %s] " % (kind, description) if description else " [%s] " % kind
        if boxes:
            out += " [text box: %s] " % " / ".join(boxes)
        return out

    def vml_picture(self, el):
        out = " "
        imagedata = el.find(".//" + V_IMAGEDATA)
        if imagedata is not None:
            self.stats["images"] += 1
            link = self.save_media(imagedata.get(R_ID))
            out = " [image](<%s>) " % link if link else " [image] "
        boxes = self.text_box_lines(el)
        if boxes:
            out += " [text box: %s] " % " / ".join(boxes)
        return out

    def embedded_object(self, el):
        self.stats["objects"] += 1
        ole = el.find(".//" + O_OLEOBJECT)
        prog_id = ole.get("ProgID") if ole is not None else None
        return " [embedded object: %s] " % prog_id if prog_id else " [embedded object] "

    # ---- paragraphs

    def collect(self, el, parts):
        for child in el:
            tag = child.tag
            if tag in (MC_FALLBACK, w("del"), w("moveFrom")):
                if tag != MC_FALLBACK:
                    self.stats["tracked"] += 1
                continue
            if tag in (w("ins"), w("moveTo")):
                self.stats["tracked"] += 1
            if tag == w("r") and is_hidden_run(child):
                continue
            if tag == w("t"):
                parts.append(child.text or "")
            elif tag in (w("tab"), w("br"), w("cr")):
                parts.append(" ")
            elif tag == w("noBreakHyphen"):
                parts.append("-")
            elif tag == w("drawing"):
                parts.append(self.drawing(child))
            elif tag == w("pict"):
                parts.append(self.vml_picture(child))
            elif tag == w("object"):
                parts.append(self.embedded_object(child))
            elif tag in (w("footnoteReference"), w("endnoteReference")):
                kind = "fn" if tag == w("footnoteReference") else "en"
                key = kind + (child.get(w("id")) or "")
                if key not in self.notes_used:
                    self.notes_used.append(key)
                parts.append("[^%s]" % key)
            elif tag == w("commentReference"):
                comment_id = child.get(w("id")) or ""
                if comment_id not in self.comments_used:
                    self.comments_used.append(comment_id)
                parts.append(" [comment %s] " % comment_id)
            else:
                self.collect(child, parts)

    def paragraph_text(self, p):
        parts = []
        self.collect(p, parts)
        return re.sub(r"\s+", " ", "".join(parts)).strip()

    def paragraph_numbering(self, p, style_id):
        num_id = None
        ilvl = None
        ppr = p.find(w("pPr"))
        if ppr is not None:
            numpr = ppr.find(w("numPr"))
            if numpr is not None:
                num_el = numpr.find(w("numId"))
                lvl_el = numpr.find(w("ilvl"))
                num_id = num_el.get(VAL) if num_el is not None else None
                ilvl = to_int(lvl_el.get(VAL), None) if lvl_el is not None else None
        if num_id is None:
            for _, info in self.styles.chain(style_id):
                if ilvl is None and info["ilvl"] is not None:
                    ilvl = info["ilvl"]
                if info["num_id"] is not None:
                    num_id = info["num_id"]
                    break
        if num_id is None or num_id == "0":
            return None, 0
        if ilvl is None:
            for sid, _ in self.styles.chain(style_id):
                ilvl = self.numbering.level_for_style(num_id, sid)
                if ilvl is not None:
                    break
        ilvl = ilvl or 0
        return num_id, min(max(ilvl, 0), 8)

    def paragraph(self, p):
        """Returns (kind, text) or None. kind is 'heading', 'list' or 'text'."""
        style_id = None
        ppr = p.find(w("pPr"))
        if ppr is not None:
            style_el = ppr.find(w("pStyle"))
            if style_el is not None:
                style_id = style_el.get(VAL)
        if self.styles.name(style_id).startswith("toc"):
            return None
        num_id, ilvl = self.paragraph_numbering(p, style_id)
        label, is_bullet = (None, False)
        if num_id is not None:
            label, is_bullet = self.numbering.next_label(num_id, ilvl)
        text = self.paragraph_text(p)
        if not text:
            return None
        level = self.styles.heading_level(style_id)
        if level is None and ppr is not None:
            outline_el = ppr.find(w("outlineLvl"))
            outline = to_int(outline_el.get(VAL), None) if outline_el is not None else None
            if outline is not None and 0 <= outline < 9:
                level = outline + 1
        if level:
            self.stats["headings"] += 1
            prefix = (label + " ") if label else ""
            return "heading", "#" * min(level, 6) + " " + prefix + text
        self.stats["paragraphs"] += 1
        indent = "  " * ilvl
        if is_bullet:
            return "list", indent + "- " + text
        if label:
            return "list", indent + label + " " + text
        return "text", text

    # ---- tables

    def cell_lines(self, container):
        lines = []
        for child in container:
            if child.tag == w("p"):
                result = self.paragraph(child)
                if result:
                    lines.append(re.sub(r"^#+\s*", "", result[1]).strip())
            elif child.tag == w("tbl"):
                for tr in children(child, w("tr")):
                    cells = [" ".join(self.cell_lines(tc)) for tc in children(tr, w("tc"))]
                    lines.append(" / ".join(cell for cell in cells if cell))
            elif child.tag in (w("sdt"), w("customXml")):
                content = child.find(w("sdtContent")) if child.tag == w("sdt") else child
                if content is not None:
                    lines.extend(self.cell_lines(content))
        return lines

    def cell_text(self, tc):
        return "<br>".join(line for line in self.cell_lines(tc) if line).replace("|", "\\|")

    def table(self, tbl):
        rows = []
        above = {}
        for tr in children(tbl, w("tr")):
            cells = []
            for tc in children(tr, w("tc")):
                span, merge = 1, None
                tcpr = tc.find(w("tcPr"))
                if tcpr is not None:
                    span_el = tcpr.find(w("gridSpan"))
                    if span_el is not None:
                        span = max(1, to_int(span_el.get(VAL), 1))
                    merge_el = tcpr.find(w("vMerge"))
                    if merge_el is not None:
                        merge = merge_el.get(VAL) or "continue"
                column = len(cells)
                text = above.get(column, "") if merge == "continue" else self.cell_text(tc)
                above[column] = text
                cells.append(text)
                cells.extend([""] * (span - 1))
            rows.append(cells)
        if not rows:
            return []
        self.stats["tables"] += 1
        width = max(len(row) for row in rows) or 1
        rows = [row + [""] * (width - len(row)) for row in rows]
        lines = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width]
        lines += ["| " + " | ".join(row) + " |" for row in rows[1:]]
        return lines

    # ---- body

    def is_table_of_contents(self, sdt):
        gallery = sdt.find("%s/%s/%s" % (w("sdtPr"), w("docPartObj"), w("docPartGallery")))
        return gallery is not None and "contents" in (gallery.get(VAL) or "").lower()

    def walk(self, container, out):
        for child in container:
            if child.tag == w("p"):
                result = self.paragraph(child)
                if result:
                    out.append(result)
            elif child.tag == w("tbl"):
                lines = self.table(child)
                if lines:
                    out.append(("table", "\n".join(lines)))
            elif child.tag == w("sdt"):
                if self.is_table_of_contents(child):
                    continue
                content = child.find(w("sdtContent"))
                if content is not None:
                    self.walk(content, out)
            elif child.tag == w("customXml"):
                self.walk(child, out)

    # ---- notes and comments

    def notes_section(self):
        texts = {}
        for part, kind, tag in (("word/footnotes.xml", "fn", "footnote"),
                                ("word/endnotes.xml", "en", "endnote")):
            root = load_xml(self.zf, part)
            if root is None:
                continue
            for note in root.findall(w(tag)):
                key = kind + (note.get(w("id")) or "")
                lines = [self.paragraph_text(p) for p in children(note, w("p"))]
                texts[key] = " ".join(line for line in lines if line)
        lines = ["[^%s]: %s" % (key, texts[key]) for key in self.notes_used if texts.get(key)]
        return ("## Footnotes\n\n" + "\n".join(lines) + "\n") if lines else ""

    def comments_section(self):
        root = load_xml(self.zf, "word/comments.xml")
        if root is None:
            return ""
        lines = []
        for comment in root.findall(w("comment")):
            comment_id = comment.get(w("id")) or ""
            author = comment.get(w("author")) or "unknown"
            text = " ".join(t for t in (self.paragraph_text(p) for p in children(comment, w("p"))) if t)
            if text:
                lines.append("- [comment %s] (%s): %s" % (comment_id, author, text))
        return ("## Reviewer comments\n\n" + "\n".join(lines) + "\n") if lines else ""


def render(blocks):
    lines = []
    previous = None
    for kind, text in blocks:
        if lines and not (kind == "list" and previous == "list"):
            lines.append("")
        lines.append(text)
        previous = kind
    return "\n".join(lines) + "\n"


def header_line(path):
    size = os.path.getsize(path)
    modified = datetime.date.fromtimestamp(os.path.getmtime(path)).strftime("%d-%b-%Y")
    today = datetime.date.today().strftime("%d-%b-%Y")
    return ("> Text extracted from `%s` (%s bytes, modified %s) on %s by sam. "
            "The original file is the source of truth.\n\n"
            % (os.path.basename(path), format(size, ","), modified, today))


def convert(input_path, output_path):
    name = os.path.basename(input_path)
    if not os.path.isfile(input_path):
        print("ERROR: not found: %s" % input_path)
        return 2
    try:
        zf = zipfile.ZipFile(input_path)
    except zipfile.BadZipFile:
        with open(input_path, "rb") as handle:
            start = handle.read(8)
        if start == OLE_SIGNATURE:
            print("ERROR: %s is an old .doc file or a password-protected .docx. Remove the "
                  "password, or save it as .docx or PDF, and try again." % name)
        else:
            print("ERROR: %s is not a Word .docx file." % name)
        return 2
    with zf:
        document = load_xml(zf, "word/document.xml")
        if document is None:
            print("ERROR: %s has no word/document.xml, so it is not a Word document." % name)
            return 2
        if document.tag == "{%s}document" % STRICT_W_NS:
            print("ERROR: %s is saved as 'Strict Open XML'. In Word choose File > Save As > "
                  "Word Document (*.docx), then try again." % name)
            return 2
        base = output_path[:-3] if output_path.lower().endswith(".md") else output_path
        converter = Converter(zf, Styles(load_xml(zf, "word/styles.xml")),
                              Numbering(load_xml(zf, "word/numbering.xml")), base + ".media")
        blocks = []
        body = document.find(w("body"))
        if body is not None:
            converter.walk(body, blocks)
        extra = [section for section in (converter.notes_section(), converter.comments_section())
                 if section]

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(header_line(input_path) + render(blocks))
        for section in extra:
            handle.write("\n" + section)

    s = converter.stats
    print("OK: wrote %s (%d headings, %d paragraphs, %d tables, %d pictures, %d embedded objects, "
          "%d footnotes, %d comments)." % (output_path, s["headings"], s["paragraphs"], s["tables"],
                                           s["images"], s["objects"], len(converter.notes_used),
                                           len(converter.comments_used)))
    if converter.saved_media:
        print("NOTE: %d picture(s) saved in %s. Open them with the Read tool: diagrams often show "
              "actors, entities and screens." % (len(converter.saved_media), converter.media_dir))
    if s["objects"]:
        print("NOTE: %d embedded object(s) (for example an Excel sheet). Their content is not in "
              "the text: ask for a PDF of those pages." % s["objects"])
    if s["tracked"]:
        print("NOTE: %d tracked change(s). Deleted text was left out and inserted text kept: ask "
              "whether the changes are agreed." % s["tracked"])
    if not blocks:
        print("WARNING: no text found. The document may contain only pictures (a scan). "
              "Save it as PDF and read the pages as images.")
    return 0


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if len(argv) != 3:
        print(__doc__)
        return 1
    try:
        return convert(argv[1], argv[2])
    except ET.ParseError as error:
        print("ERROR: the Word file is damaged (%s). Open it in Word, save it again, and "
              "try again." % error)
    except OSError as error:
        print("ERROR: %s" % error)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
