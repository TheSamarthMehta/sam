#!/usr/bin/env python3
"""Check whether sam's text copy of a document was made from this exact file.

Usage:
    python srs_check.py <the document> <its text copy>

The text copy is the `.extracted.md` file, or the `.extracted` folder of a PDF
that was read page by page (its `_index.md` holds the first line).

Prints one word, then a short explanation:
  SAME      the copy was made from a file with the same size and date: reuse it
  CHANGED   the file is different now: extract it again
  MISSING   there is no text copy yet: extract it

Exit codes: 0 for these three answers, 1 wrong usage, 2 the document is missing.
Part of sam (Spec -> Approve -> Make).
"""

import datetime
import os
import re
import sys

HEADER = re.compile(r"\(([\d,]+) bytes, modified (\d{2}-[A-Za-z]{3}-\d{4})\)")


def describe(path):
    size = os.path.getsize(path)
    modified = datetime.date.fromtimestamp(os.path.getmtime(path)).strftime("%d-%b-%Y")
    return size, modified


def first_line(copy_path):
    if os.path.isdir(copy_path):
        copy_path = os.path.join(copy_path, "_index.md")
    if not os.path.isfile(copy_path):
        return None
    with open(copy_path, encoding="utf-8", errors="replace") as handle:
        for _ in range(3):
            line = handle.readline()
            if HEADER.search(line):
                return line
    return ""


def check(document, copy_path):
    if not os.path.isfile(document):
        print("ERROR: not found: %s" % document)
        return 2
    size, modified = describe(document)
    now = "%s bytes, modified %s" % (format(size, ","), modified)
    line = first_line(copy_path)
    if line is None:
        print("MISSING: there is no text copy yet. Extract the file (%s)." % now)
        return 0
    match = HEADER.search(line)
    if match and int(match.group(1).replace(",", "")) == size and match.group(2) == modified:
        print("SAME: the text copy was made from this file (%s). Reuse it." % now)
        return 0
    was = "%s bytes, modified %s" % (match.group(1), match.group(2)) if match else "an unknown file"
    print("CHANGED: the file is now %s, but the text copy was made from %s. "
          "Extract it again." % (now, was))
    return 0


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if len(argv) != 3:
        print(__doc__)
        return 1
    try:
        return check(argv[1], argv[2])
    except OSError as error:
        print("ERROR: %s" % error)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
