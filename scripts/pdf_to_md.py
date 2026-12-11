#!/usr/bin/env python3
"""Convert a PDF to Markdown text, with a "--- Page N ---" line before each page.

Usage:
    python pdf_to_md.py <input.pdf> <output.md>

Uses the free `pdftotext` tool. The Xpdf version comes with Git for Windows;
on macOS run `brew install poppler`; on Linux install `poppler-utils`.

The script avoids `-layout`: in requirement tables it can print an ID on the
line of the requirement above it. It uses `-simple` with Xpdf and `-raw` with
Poppler, which keep each ID next to its own text.

Exit codes:
  0  OK
  1  wrong usage
  2  error (file missing, damaged or password-protected)
  3  NO-PDFTOTEXT: pdftotext was not found; read the PDF with the Read tool
  4  LITTLE-TEXT: most pages have almost no text (a scan); read them as images

Part of sam (Spec -> Approve -> Make).
"""

import datetime
import os
import shutil
import subprocess
import sys

WINDOWS_PLACES = [
    r"C:\Program Files\Git\mingw64\bin\pdftotext.exe",
    r"C:\Program Files (x86)\Git\mingw64\bin\pdftotext.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\Git\mingw64\bin\pdftotext.exe"),
]
UNIX_PLACES = ["/opt/homebrew/bin/pdftotext", "/usr/local/bin/pdftotext", "/usr/bin/pdftotext"]
MIN_CHARACTERS_PER_PAGE = 30


def find_pdftotext():
    found = shutil.which("pdftotext")
    if found:
        return found
    git = shutil.which("git")
    if git:
        root = os.path.dirname(os.path.dirname(os.path.realpath(git)))
        for relative in ("mingw64/bin/pdftotext.exe", "bin/pdftotext.exe",
                         "../mingw64/bin/pdftotext.exe"):
            path = os.path.normpath(os.path.join(root, relative))
            if os.path.isfile(path):
                return path
    for path in WINDOWS_PLACES + UNIX_PLACES:
        if path and os.path.isfile(path):
            return path
    return None


def text_mode(tool):
    """`-simple` for Xpdf's pdftotext, `-raw` for Poppler's (which has no `-simple`)."""
    try:
        result = subprocess.run([tool, "-v"], capture_output=True, timeout=30)
        about = (result.stdout + result.stderr).decode("utf-8", "replace").lower()
    except (OSError, subprocess.SubprocessError):
        about = ""
    if "glyph" in about or "xpdf" in about:
        return "-simple"
    return "-raw"


def header_line(path):
    size = os.path.getsize(path)
    modified = datetime.date.fromtimestamp(os.path.getmtime(path)).strftime("%d-%b-%Y")
    today = datetime.date.today().strftime("%d-%b-%Y")
    return ("> Text extracted from `%s` (%s bytes, modified %s) on %s by sam. "
            "The original file is the source of truth.\n\n"
            % (os.path.basename(path), format(size, ","), modified, today))


def convert(input_path, output_path, tool=None):
    if not os.path.isfile(input_path):
        print("ERROR: not found: %s" % input_path)
        return 2
    tool = tool or find_pdftotext()
    if not tool:
        print("NO-PDFTOTEXT: pdftotext was not found. Read the PDF with the Read tool instead.")
        return 3
    result = subprocess.run([tool, text_mode(tool), "-enc", "UTF-8", input_path, "-"],
                            capture_output=True)
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", "replace").strip()
        if "password" in message.lower():
            print("ERROR: the PDF is password-protected. Ask for a copy without a password.")
        else:
            print("ERROR: pdftotext could not read the PDF: %s" % message[:300])
        return 2
    text = result.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    pages = text.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(header_line(input_path))
        for number, page in enumerate(pages, 1):
            body = "\n".join(line.rstrip() for line in page.split("\n")).strip("\n")
            handle.write("--- Page %d ---\n\n%s\n\n" % (number, body))

    sizes = [len("".join(page.split())) for page in pages]
    thin = [number for number, size in enumerate(sizes, 1) if size < MIN_CHARACTERS_PER_PAGE]
    print("OK: wrote %s (%d pages)." % (output_path, len(pages)))
    if not pages or len(thin) > len(pages) / 2:
        print("LITTLE-TEXT: most pages have almost no text, so the PDF is probably scanned. "
              "Read it with the Read tool instead.")
        return 4
    if thin:
        print("NOTE: page(s) %s have almost no text (pictures or scans). Read those pages with "
              "the Read tool." % ", ".join(str(number) for number in thin))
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
    except OSError as error:
        print("ERROR: %s" % error)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
