"""Tests for pdf_to_md.py. Run from the sam folder:

    python -m unittest discover -s scripts/tests -v

The tests that need the real pdftotext tool are skipped when it isn't installed.
"""

import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import pdf_to_md  # noqa: E402

HAS_PDFTOTEXT = pdf_to_md.find_pdftotext() is not None


def make_pdf(path, page_texts):
    """Write a small, valid PDF with one line of text per page ('' = an empty page)."""
    objects = {}
    count = len(page_texts)
    page_ids = [4 + 2 * i for i in range(count)]
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    kids = " ".join("%d 0 R" % page_id for page_id in page_ids)
    objects[2] = ("<< /Type /Pages /Kids [%s] /Count %d >>" % (kids, count)).encode()
    objects[3] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    for page_id, text in zip(page_ids, page_texts):
        stream = ("BT /F1 12 Tf 72 720 Td (%s) Tj ET" % text).encode("latin-1")
        objects[page_id] = ("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                            "/Resources << /Font << /F1 3 0 R >> >> /Contents %d 0 R >>"
                            % (page_id + 1)).encode()
        objects[page_id + 1] = (b"<< /Length %d >>\nstream\n" % len(stream)) + stream + b"\nendstream"
    out = bytearray(b"%PDF-1.4\n")
    offsets = {}
    for number in sorted(objects):
        offsets[number] = len(out)
        out += b"%d 0 obj\n" % number + objects[number] + b"\nendobj\n"
    xref = len(out)
    size = max(objects) + 1
    out += b"xref\n0 %d\n0000000000 65535 f \n" % size
    for number in range(1, size):
        out += b"%010d 00000 n \n" % offsets[number]
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (size, xref)
    with open(path, "wb") as handle:
        handle.write(bytes(out))
    return path


class PdfToMdTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.out = os.path.join(self.tmp, "out.md")

    def convert_quietly(self, path):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            code = pdf_to_md.convert(path, self.out)
        return code, printed.getvalue()

    def test_missing_file(self):
        code, printed = self.convert_quietly(os.path.join(self.tmp, "nope.pdf"))
        self.assertEqual(code, 2)
        self.assertIn("not found", printed)

    def test_no_pdftotext(self):
        pdf = make_pdf(os.path.join(self.tmp, "a.pdf"), ["The system shall register students."])
        with mock.patch.object(pdf_to_md, "find_pdftotext", return_value=None):
            code, printed = self.convert_quietly(pdf)
        self.assertEqual(code, 3)
        self.assertIn("NO-PDFTOTEXT", printed)

    def test_mode_avoids_layout(self):
        def fake_version(text):
            return mock.Mock(stdout=b"", stderr=text.encode())
        with mock.patch.object(pdf_to_md.subprocess, "run", return_value=fake_version(
                "pdftotext version 4.00\nCopyright 1996-2017 Glyph & Cog, LLC")):
            self.assertEqual(pdf_to_md.text_mode("pdftotext"), "-simple")
        with mock.patch.object(pdf_to_md.subprocess, "run", return_value=fake_version(
                "pdftotext version 22.02.0\nCopyright 2005-2022 The Poppler Developers")):
            self.assertEqual(pdf_to_md.text_mode("pdftotext"), "-raw")

    @unittest.skipUnless(HAS_PDFTOTEXT, "pdftotext is not installed")
    def test_pages_are_marked(self):
        pdf = make_pdf(os.path.join(self.tmp, "Shiksha SRS.pdf"),
                       ["Page one: the system shall register students on day one.",
                        "Page two: the system shall collect fees every month."])
        code, printed = self.convert_quietly(pdf)
        self.assertEqual(code, 0, printed)
        with open(self.out, encoding="utf-8") as handle:
            text = handle.read()
        self.assertRegex(text.splitlines()[0], r"^> Text extracted from `Shiksha SRS\.pdf` "
                                               r"\([\d,]+ bytes, modified ")
        self.assertIn("--- Page 1 ---", text)
        self.assertIn("--- Page 2 ---", text)
        self.assertLess(text.index("register students"), text.index("--- Page 2 ---"))
        self.assertGreater(text.index("collect fees"), text.index("--- Page 2 ---"))

    @unittest.skipUnless(HAS_PDFTOTEXT, "pdftotext is not installed")
    def test_one_empty_page_is_named(self):
        pdf = make_pdf(os.path.join(self.tmp, "b.pdf"),
                       ["Page one: the system shall register students on day one.", "",
                        "Page three: the system shall print a receipt for each payment."])
        code, printed = self.convert_quietly(pdf)
        self.assertEqual(code, 0, printed)
        self.assertIn("page(s) 2 have almost no text", printed)

    @unittest.skipUnless(HAS_PDFTOTEXT, "pdftotext is not installed")
    def test_scanned_pdf(self):
        pdf = make_pdf(os.path.join(self.tmp, "scan.pdf"), ["", ""])
        code, printed = self.convert_quietly(pdf)
        self.assertEqual(code, 4)
        self.assertIn("LITTLE-TEXT", printed)


if __name__ == "__main__":
    unittest.main()
