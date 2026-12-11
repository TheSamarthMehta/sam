"""Tests for docx_to_md.py. Run from the sam folder:

    python -m unittest discover -s scripts/tests -v
"""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import docx_to_md  # noqa: E402

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"')

STYLES = """<?xml version="1.0" encoding="UTF-8"?>
<w:styles %s>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>
    <w:pPr><w:numPr><w:numId w:val="1"/></w:numPr><w:outlineLvl w:val="0"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/>
    <w:basedOn w:val="Heading1"/>
    <w:pPr><w:numPr><w:ilvl w:val="1"/><w:numId w:val="1"/></w:numPr><w:outlineLvl w:val="1"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/></w:style>
</w:styles>""" % NS

NUMBERING = """<?xml version="1.0" encoding="UTF-8"?>
<w:numbering %s>
  <w:abstractNum w:abstractNumId="0">
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%%1."/></w:lvl>
    <w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%%1.%%2"/></w:lvl>
  </w:abstractNum>
  <w:abstractNum w:abstractNumId="1">
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="*"/></w:lvl>
  </w:abstractNum>
  <w:abstractNum w:abstractNumId="2">
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="FR-%%1"/></w:lvl>
  </w:abstractNum>
  <w:abstractNum w:abstractNumId="3">
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="lowerLetter"/><w:lvlText w:val="(%%1)"/></w:lvl>
  </w:abstractNum>
  <w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
  <w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>
  <w:num w:numId="3"><w:abstractNumId w:val="2"/></w:num>
  <w:num w:numId="4"><w:abstractNumId w:val="3"/></w:num>
</w:numbering>""" % NS


def para(text, style=None, num=None, extra=""):
    ppr = ""
    if style or num:
        ppr = "<w:pPr>"
        if style:
            ppr += '<w:pStyle w:val="%s"/>' % style
        if num:
            ppr += '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="%s"/></w:numPr>' % num
        ppr += "</w:pPr>"
    return "<w:p>%s<w:r><w:t xml:space=\"preserve\">%s</w:t></w:r>%s</w:p>" % (ppr, text, extra)


def cell(text):
    return "<w:tc>%s</w:tc>" % para(text)


BODY = "".join([
    para("Introduction 1", style="TOC1"),
    para("Introduction", style="Heading1"),
    para("This is the introduction."),
    para("Booking", style="Heading1"),
    para("Rules", style="Heading2"),
    para("A patient can book a slot.", num="3"),
    para("A patient can cancel ", num="3",
         extra="<w:del><w:r><w:delText>never</w:delText></w:r></w:del>"
               "<w:r><w:t>before the visit.</w:t></w:r>"),
    para("first bullet", num="2"),
    para("second bullet", num="2"),
    "<w:tbl>"
    "<w:tr>" + cell("Field") + cell("Required") + "</w:tr>"
    "<w:tr>" + cell("Name") + cell("Yes | always") + "</w:tr>"
    "</w:tbl>",
    para("Fees", style="Heading2"),
    para("option one", num="4"),
    para("option two", num="4"),
    "<w:p><w:r><w:drawing><wp:inline><wp:docPr id=\"1\" name=\"Picture 1\" descr=\"Booking flow\"/>"
    "</wp:inline></w:drawing></w:r></w:p>",
    para("Reports", style="Heading1"),
])

DOCUMENT = """<?xml version="1.0" encoding="UTF-8"?>
<w:document %s><w:body>%s</w:body></w:document>""" % (NS, BODY)


class DocxToMdTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.docx = os.path.join(self.tmp, "Sample SRS.docx")
        with zipfile.ZipFile(self.docx, "w") as zf:
            zf.writestr("word/document.xml", DOCUMENT)
            zf.writestr("word/styles.xml", STYLES)
            zf.writestr("word/numbering.xml", NUMBERING)
        self.out = os.path.join(self.tmp, "out.md")
        self.assertEqual(docx_to_md.convert(self.docx, self.out), 0)
        with open(self.out, encoding="utf-8") as handle:
            self.text = handle.read()
        self.lines = self.text.splitlines()

    def test_header_names_the_file(self):
        self.assertTrue(self.lines[0].startswith("> Text extracted from `Sample SRS.docx`"))

    def test_heading_numbers_are_kept(self):
        self.assertIn("# 1. Introduction", self.lines)
        self.assertIn("# 2. Booking", self.lines)
        self.assertIn("## 2.1 Rules", self.lines)
        self.assertIn("## 2.2 Fees", self.lines)
        self.assertIn("# 3. Reports", self.lines)

    def test_numbered_list_labels_are_kept(self):
        self.assertIn("FR-1 A patient can book a slot.", self.lines)
        self.assertIn("FR-2 A patient can cancel before the visit.", self.lines)
        self.assertIn("(a) option one", self.lines)
        self.assertIn("(b) option two", self.lines)

    def test_deleted_text_is_skipped(self):
        self.assertNotIn("never", self.text)

    def test_bullets(self):
        self.assertIn("- first bullet", self.lines)
        self.assertIn("- second bullet", self.lines)

    def test_table_with_escaped_pipe(self):
        self.assertIn("| Field | Required |", self.lines)
        self.assertIn("|---|---|", self.lines)
        self.assertIn("| Name | Yes \\| always |", self.lines)

    def test_image_marker(self):
        self.assertIn("[image: Booking flow]", self.text)

    def test_table_of_contents_is_skipped(self):
        self.assertNotIn("Introduction 1", self.text)

    def test_not_a_docx(self):
        bad = os.path.join(self.tmp, "old.doc")
        with open(bad, "wb") as handle:
            handle.write(b"not a zip file")
        self.assertEqual(docx_to_md.convert(bad, os.path.join(self.tmp, "x.md")), 2)


# ------------------------------------------------- a harder, more real file --

NS2 = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
       'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
       'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
       'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
       'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
       'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
       'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
       'xmlns:v="urn:schemas-microsoft-com:vml" '
       'xmlns:o="urn:schemas-microsoft-com:office:office"')

NUMBERING2 = """<?xml version="1.0" encoding="UTF-8"?>
<w:numbering __NS__>
  <w:abstractNum w:abstractNumId="10">
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/></w:lvl>
    <w:lvl w:ilvl="1"><w:start w:val="1"/><w:lvlRestart w:val="0"/><w:numFmt w:val="decimal"/>
      <w:lvlText w:val="%1.%2"/></w:lvl>
  </w:abstractNum>
  <w:abstractNum w:abstractNumId="11">
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1)"/></w:lvl>
  </w:abstractNum>
  <w:abstractNum w:abstractNumId="20">
    <w:styleLink w:val="MyList"/>
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="upperRoman"/><w:lvlText w:val="%1."/></w:lvl>
  </w:abstractNum>
  <w:abstractNum w:abstractNumId="21"><w:numStyleLink w:val="MyList"/></w:abstractNum>
  <w:num w:numId="10"><w:abstractNumId w:val="10"/></w:num>
  <w:num w:numId="11"><w:abstractNumId w:val="11"/>
    <w:lvlOverride w:ilvl="0"><w:startOverride w:val="5"/></w:lvlOverride></w:num>
  <w:num w:numId="20"><w:abstractNumId w:val="21"/></w:num>
</w:numbering>""".replace("__NS__", NS2)

FOOTNOTES = """<?xml version="1.0" encoding="UTF-8"?>
<w:footnotes __NS__>
  <w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>
  <w:footnote w:id="1"><w:p><w:r><w:footnoteRef/></w:r>
    <w:r><w:t xml:space="preserve"> Except for scholarship students.</w:t></w:r></w:p></w:footnote>
</w:footnotes>""".replace("__NS__", NS2)

COMMENTS = """<?xml version="1.0" encoding="UTF-8"?>
<w:comments __NS__>
  <w:comment w:id="0" w:author="Accounts" w:date="2026-12-01T10:00:00Z">
    <w:p><w:r><w:annotationRef/></w:r><w:r><w:t>TBD - confirm with accounts</w:t></w:r></w:p>
  </w:comment>
</w:comments>""".replace("__NS__", NS2)

RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
    Target="media/image1.png"/>
  <Relationship Id="rId9" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
    Target="https://example.com" TargetMode="External"/>
</Relationships>"""


def run(text):
    return "<w:r><w:t xml:space=\"preserve\">%s</w:t></w:r>" % text


def list_para(text, num, ilvl=0):
    return ('<w:p><w:pPr><w:numPr><w:ilvl w:val="%d"/><w:numId w:val="%s"/></w:numPr></w:pPr>%s</w:p>'
            % (ilvl, num, run(text)))


def plain_cell(text, merge=None):
    tcpr = ""
    if merge == "restart":
        tcpr = '<w:tcPr><w:vMerge w:val="restart"/></w:tcPr>'
    elif merge == "continue":
        tcpr = "<w:tcPr><w:vMerge/></w:tcPr>"
    return "<w:tc>%s<w:p>%s</w:p></w:tc>" % (tcpr, run(text) if text else "")


BOX = "<w:txbxContent><w:p>%s</w:p></w:txbxContent>" % run("Box note")

BODY2 = "".join([
    "<w:p>%s<w:r><w:footnoteReference w:id=\"1\"/></w:r></w:p>" % run("Fees are paid monthly."),
    "<w:p>%s<w:r><w:commentReference w:id=\"0\"/></w:r></w:p>" % run("Late fee is 2 percent."),
    "<w:p>%s<w:r><w:rPr><w:vanish/></w:rPr><w:t>SECRET-HIDDEN</w:t></w:r></w:p>" % run("Visible part."),
    "<w:p><w:moveFrom w:id=\"5\" w:author=\"x\">%s</w:moveFrom>"
    "<w:moveTo w:id=\"6\" w:author=\"x\">%s</w:moveTo></w:p>" % (run("OLD-PLACE"), run("New place.")),
    # A text box: Word stores it twice (mc:Choice and mc:Fallback). It must appear once.
    "<w:p><w:r><mc:AlternateContent><mc:Choice Requires=\"wps\"><w:drawing><wp:anchor>"
    "<wp:docPr id=\"3\" name=\"Text Box 3\"/><a:graphic>"
    "<a:graphicData uri=\"http://schemas.microsoft.com/office/word/2010/wordprocessingShape\">"
    "<wps:wsp><wps:txbx>" + BOX + "</wps:txbx></wps:wsp></a:graphicData></a:graphic>"
    "</wp:anchor></w:drawing></mc:Choice><mc:Fallback><w:pict><v:shape><v:textbox>" + BOX +
    "</v:textbox></v:shape></w:pict></mc:Fallback></mc:AlternateContent></w:r></w:p>",
    # A real picture, saved next to the output.
    "<w:p><w:r><w:drawing><wp:inline><wp:docPr id=\"4\" name=\"Picture 4\" descr=\"Fee flow\"/>"
    "<a:graphic><a:graphicData uri=\"http://schemas.openxmlformats.org/drawingml/2006/picture\">"
    "<pic:pic><pic:blipFill><a:blip r:embed=\"rId5\"/></pic:blipFill></pic:pic>"
    "</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>",
    # An Excel sheet pasted in as an object.
    "<w:p><w:r><w:object><v:shape id=\"_x0000_i1025\"/>"
    "<o:OLEObject Type=\"Embed\" ProgID=\"Excel.Sheet.12\" ShapeID=\"_x0000_i1025\" r:id=\"rId6\"/>"
    "</w:object></w:r></w:p>",
    # A table with a cell merged downwards and a row inside a content control.
    "<w:tbl>"
    "<w:tr>" + plain_cell("Course") + plain_cell("Fee") + "</w:tr>"
    "<w:tr>" + plain_cell("JEE", "restart") + plain_cell("90000") + "</w:tr>"
    "<w:tr>" + plain_cell("", "continue") + plain_cell("95000") + "</w:tr>"
    "<w:sdt><w:sdtContent><w:tr>" + plain_cell("NEET") + plain_cell("85000") + "</w:tr>"
    "</w:sdtContent></w:sdt>"
    "</w:tbl>",
    list_para("first", "10"),
    list_para("first sub", "10", 1),
    list_para("second", "10"),
    list_para("second sub", "10", 1),
    list_para("override one", "11"),
    list_para("override two", "11"),
    list_para("linked item", "20"),
])

DOCUMENT2 = """<?xml version="1.0" encoding="UTF-8"?>
<w:document __NS__><w:body>__BODY__</w:body></w:document>""".replace("__NS__", NS2).replace(
    "__BODY__", BODY2)

PNG_BYTES = b"\x89PNG\r\n\x1a\nnot-really-a-picture"


def write_docx(path, document, extra=None):
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("word/document.xml", document)
        for name, data in (extra or {}).items():
            zf.writestr(name, data)


class HarderDocxTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.docx = os.path.join(self.tmp, "Fee SRS.docx")
        write_docx(self.docx, DOCUMENT2, {
            "word/numbering.xml": NUMBERING2,
            "word/footnotes.xml": FOOTNOTES,
            "word/comments.xml": COMMENTS,
            "word/_rels/document.xml.rels": RELS,
            "word/media/image1.png": PNG_BYTES,
        })
        self.out = os.path.join(self.tmp, "out.md")
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(docx_to_md.convert(self.docx, self.out), 0)
        self.printed = printed.getvalue()
        with open(self.out, encoding="utf-8") as handle:
            self.text = handle.read()
        self.lines = self.text.splitlines()

    def test_header_has_size_and_dates(self):
        self.assertRegex(self.lines[0], r"^> Text extracted from `Fee SRS\.docx` \([\d,]+ bytes, "
                                        r"modified \d\d-\w{3}-\d{4}\) on \d\d-\w{3}-\d{4} by sam\.")

    def test_footnotes(self):
        self.assertIn("Fees are paid monthly.[^fn1]", self.lines)
        self.assertIn("## Footnotes", self.lines)
        self.assertIn("[^fn1]: Except for scholarship students.", self.lines)

    def test_reviewer_comments(self):
        self.assertIn("Late fee is 2 percent. [comment 0]", self.lines)
        self.assertIn("## Reviewer comments", self.lines)
        self.assertIn("- [comment 0] (Accounts): TBD - confirm with accounts", self.lines)

    def test_hidden_and_moved_away_text_is_skipped(self):
        self.assertIn("Visible part.", self.lines)
        self.assertNotIn("SECRET-HIDDEN", self.text)
        self.assertIn("New place.", self.lines)
        self.assertNotIn("OLD-PLACE", self.text)
        self.assertIn("tracked change", self.printed)

    def test_text_box_appears_once(self):
        self.assertEqual(self.text.count("Box note"), 1)

    def test_picture_is_saved_and_linked(self):
        self.assertIn("[image: Fee flow](<out.media/image1.png>)", self.text)
        with open(os.path.join(self.tmp, "out.media", "image1.png"), "rb") as handle:
            self.assertEqual(handle.read(), PNG_BYTES)

    def test_embedded_object_is_marked(self):
        self.assertIn("[embedded object: Excel.Sheet.12]", self.text)
        self.assertIn("embedded object", self.printed)

    def test_merged_cells_and_wrapped_rows(self):
        self.assertIn("| Course | Fee |", self.lines)
        self.assertIn("| JEE | 90000 |", self.lines)
        self.assertIn("| JEE | 95000 |", self.lines)
        self.assertIn("| NEET | 85000 |", self.lines)

    def test_level_that_never_restarts(self):
        self.assertIn("1. first", self.lines)
        self.assertIn("  1.1 first sub", self.lines)
        self.assertIn("2. second", self.lines)
        self.assertIn("  2.2 second sub", self.lines)

    def test_start_override(self):
        self.assertIn("5) override one", self.lines)
        self.assertIn("6) override two", self.lines)

    def test_list_style_link(self):
        self.assertIn("I. linked item", self.lines)


class ProblemFilesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def convert_quietly(self, path, out=None):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            code = docx_to_md.convert(path, out or os.path.join(self.tmp, "x.md"))
        return code, printed.getvalue()

    def test_old_doc_or_password(self):
        path = os.path.join(self.tmp, "locked.docx")
        with open(path, "wb") as handle:
            handle.write(docx_to_md.OLE_SIGNATURE + b"\0" * 64)
        code, printed = self.convert_quietly(path)
        self.assertEqual(code, 2)
        self.assertIn("password", printed)

    def test_strict_open_xml(self):
        path = os.path.join(self.tmp, "strict.docx")
        write_docx(path, '<w:document xmlns:w="http://purl.oclc.org/ooxml/wordprocessingml/main">'
                         '<w:body/></w:document>')
        code, printed = self.convert_quietly(path)
        self.assertEqual(code, 2)
        self.assertIn("Strict Open XML", printed)

    def test_missing_file(self):
        code, printed = self.convert_quietly(os.path.join(self.tmp, "nope.docx"))
        self.assertEqual(code, 2)
        self.assertIn("not found", printed)

    def test_damaged_xml(self):
        path = os.path.join(self.tmp, "damaged.docx")
        write_docx(path, "<w:document")
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            code = docx_to_md.main(["docx_to_md.py", path, os.path.join(self.tmp, "x.md")])
        self.assertEqual(code, 2)
        self.assertIn("damaged", printed.getvalue())

    def test_output_folder_is_created(self):
        path = os.path.join(self.tmp, "ok.docx")
        write_docx(path, DOCUMENT2)
        out = os.path.join(self.tmp, "new", "folder", "ok.md")
        code, _ = self.convert_quietly(path, out)
        self.assertEqual(code, 0)
        self.assertTrue(os.path.isfile(out))

    def test_non_english_file_name_through_a_pipe(self):
        path = os.path.join(self.tmp, "SRS-ગુજરાત.docx")
        write_docx(path, DOCUMENT2)
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
        result = subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), "docx_to_md.py"),
                                 path, path + ".extracted.md"], capture_output=True, env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
