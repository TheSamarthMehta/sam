"""Tests for srs_check.py. Run from the sam folder:

    python -m unittest discover -s scripts/tests -v
"""

import contextlib
import io
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import docx_to_md  # noqa: E402
import srs_check  # noqa: E402


class SrsCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.srs = os.path.join(self.tmp, "SRS.pdf")
        with open(self.srs, "wb") as handle:
            handle.write(b"%PDF-1.4 first version")
        self.copy = self.srs + ".extracted.md"

    def run_check(self, copy=None):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            code = srs_check.check(self.srs, copy or self.copy)
        return code, printed.getvalue()

    def write_copy(self, path=None):
        with open(path or self.copy, "w", encoding="utf-8") as handle:
            handle.write(docx_to_md.header_line(self.srs) + "text\n")

    def test_missing(self):
        code, printed = self.run_check()
        self.assertEqual(code, 0)
        self.assertTrue(printed.startswith("MISSING"))

    def test_same(self):
        self.write_copy()
        code, printed = self.run_check()
        self.assertEqual(code, 0)
        self.assertTrue(printed.startswith("SAME"), printed)

    def test_changed_size(self):
        self.write_copy()
        with open(self.srs, "ab") as handle:
            handle.write(b" and a new page")
        _, printed = self.run_check()
        self.assertTrue(printed.startswith("CHANGED"), printed)

    def test_changed_date(self):
        self.write_copy()
        old = time.time() - 5 * 24 * 3600
        os.utime(self.srs, (old, old))
        _, printed = self.run_check()
        self.assertTrue(printed.startswith("CHANGED"), printed)

    def test_copy_without_header(self):
        with open(self.copy, "w", encoding="utf-8") as handle:
            handle.write("# Some notes\n")
        _, printed = self.run_check()
        self.assertTrue(printed.startswith("CHANGED"), printed)

    def test_folder_read_page_by_page(self):
        folder = self.srs + ".extracted"
        os.makedirs(folder)
        self.write_copy(os.path.join(folder, "_index.md"))
        _, printed = self.run_check(folder)
        self.assertTrue(printed.startswith("SAME"), printed)

    def test_document_missing(self):
        with contextlib.redirect_stdout(io.StringIO()):
            code = srs_check.check(os.path.join(self.tmp, "nope.pdf"), self.copy)
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
