# Reading the SRS and other documents

`<sam folder>` below is sam's plugin folder. The skill you are running gives its full path: use it in the commands.

## 1. Find the document

1. If the user typed a path after the command, use it.
2. If sam already chose the SRS (an earlier run of `/sam:init`), use it **without asking**. The "SRS" row of "How this file was made" in `docs/domain/overview.md` gives the original's path, and its copy is in `docs/requirements/srs/`. Check two things:
   - **Has it changed?** Run `srs_check.py` (section 2) on the **original** and the text copy: sam's own copy never changes, so checking the copy proves nothing. If the original is gone, use the copy, and say so.
   - **Is there a newer one?** Run the Glob patterns of item 4 again. A file that looks like an SRS, isn't the known one, and is newer than it (for example `… v1.1.pdf`) may be a new version: ask (AskUserQuestion, header `New SRS`) as section 2 says for CHANGED.
3. Otherwise look in `docs/requirements/srs/`. Ignore `*.extracted.md` files, `*.old-*` files, the `samples/` folder (the business's papers), and the `*.extracted/` and `*.media/` folders: they are sam's copies.
4. Otherwise search the project with Glob. **Glob is case-sensitive**, so use patterns like these:
   - `**/*[Ss][Rr][Ss]*.{pdf,docx,doc,md,txt}`
   - `**/*[Rr][Ee][Qq][Uu][Ii][Rr][Ee][Mm][Ee][Nn][Tt]*.{pdf,docx,doc,md,txt}`
   - `**/*[Ss][Pp][Ee][Cc][Ii][Ff][Ii][Cc][Aa][Tt][Ii][Oo][Nn]*.{pdf,docx,doc,md,txt}`
   - `**/*[Bb][Rr][Dd]*.{pdf,docx,doc,md,txt}`

   Skip `node_modules`, `bin`, `obj`, `dist`, `build`, `.git`, `venv`, `.venv`, `vendor`, sam's own files under `docs/`, and `requirements*.txt` (a list of Python packages, not an SRS).
5. One found: confirm it (AskUserQuestion, header `SRS`): "I'll read `<path>` as the SRS (the requirements document). Is that the right file?" → **Yes, use it** / **No, it's another file**. On **No**, ask for the right path in plain text, or go on with item 6 if there is none. Several found: ask which one (header `SRS`), one option per file, newest first (at most 4).
6. None found: an SRS often has another name, such as "Hospital Management System.pdf" or "Synopsis.docx". Ask (AskUserQuestion, header `SRS`): "I couldn't find an SRS (requirements document). Do you have one?" → **No, ask me instead** / **Yes, I'll give the path**. On **No**, follow the skill's "No SRS?" section.

## 2. Keep the original safe

- **Copy** the original into `docs/requirements/srs/`, keeping its date: `cp -p "<file>" docs/requirements/srs/` (in PowerShell, `Copy-Item` keeps it). Never change the original.
- **Its text** goes in `docs/requirements/srs/<original file name>.extracted.md`, for example `Hospital-SRS-v2.pdf.extracted.md`. Make it from the copy. Its first line is:

  ```markdown
  > Text extracted from `Hospital-SRS-v2.pdf` (2,431,877 bytes, modified 09-Dec-2026) on 10-Dec-2026 by sam. The original file is the source of truth.
  ```

  The scripts in section 3 write this line themselves. Keep the original's section numbers (`4.2`) and page markers (`--- Page 12 ---`), so later steps can point to them.
- **Record where the original is:** its path from the project folder, such as `client-docs/Hospital-SRS-v2.pdf`. `/sam:init` writes it in the "SRS" row of "How this file was made" in `overview.md`, and later runs check that file for changes.
- **Reuse or extract again?** If a text copy already exists, run `python "<sam folder>/scripts/srs_check.py" "<the original SRS file>" "<its .extracted.md>"`:
  - **SAME:** reuse the text copy.
  - **MISSING:** extract it.
  - **CHANGED:** the SRS has a new version with the same name. Ask (AskUserQuestion, header `New SRS`): **Use the new one** / **Keep the old one**. To use the new one, rename the old copy and its text to `<name>.old-<date>.<ext>` and `<name>.old-<date>.<ext>.extracted.md`, then copy and extract again, and update the files from it (`running-again.md`). Outside `/sam:init`, tell the user to run `/sam:init` to include the changes. The database and the specs may then need a check too.

## 3. By file type

Run the scripts with `python`. If `python` is missing or prints "Python was not found", try `python3`, then `py -3`. If a script isn't found, the path is wrong: fix the path before you try anything else.

| Type | How to read it |
|---|---|
| `.md`, `.txt` | Read it directly; read long files in parts (offset and limit). The text copy is the file itself with the first line from section 2 added at the top. |
| `.pdf` | Run `python "<sam folder>/scripts/pdf_to_md.py" "<file.pdf>" "<output .extracted.md>"`. It writes the text with a `--- Page N ---` line before each page. If it prints **NO-PDFTOTEXT** (exit code 3) or **LITTLE-TEXT** (exit code 4: a scanned PDF), read the PDF with the Read tool instead (below). If it names pages with almost no text, read those pages with the Read tool too: they are pictures or scans. |
| `.docx` | Run `python "<sam folder>/scripts/docx_to_md.py" "<file.docx>" "<output .extracted.md>"`. It keeps heading and list numbers, tables, footnotes and reviewer comments, and saves pictures in a `.media` folder next to the text. Then read what it printed: **pictures:** open each saved picture with the Read tool, because diagrams often show actors, entities and screens · **embedded objects** (an Excel sheet pasted in) and `.emf`/`.wmf` pictures can't be read: ask the user for a PDF of those pages · **tracked changes** mean the document isn't final: add a question asking whether the changes are agreed. If Python can't run at all, ask the user to save the file as PDF. |
| `.doc` (old Word) | Ask the user to save it as `.docx` or PDF. |
| Google Docs or a web link | Ask the user to download it as `.docx` or PDF. |
| Images (`.png`, `.jpg`) | Read them with the Read tool; each image is a page. |

**Reading a PDF with the Read tool** (only when the script can't): read 20 pages per call (`pages: "1-20"`, then `"21-40"` …). Write each part to its own file before you read the next one: `docs/requirements/srs/<name>.extracted/p001-020.md`, `p021-040.md` and so on, with a `--- Page N ---` line before each page. Keep `<name>.extracted/_index.md`: the first line from section 2, then one row per part with its pages, its main headings, and ✅ once it is written. On a re-run, continue after the last ✅ part.

## 4. Read all of it

- Read the **whole** document, not just the beginning. Go part by part, and save what you find after each part (`rules.md` §7).
- **A part** is one module or topic of the document: usually one numbered section (§2), or one sub-section (§3.1) when a section covers several modules. Keep a part to about 10 pages; join short neighbouring sections.
- Note the section (`§4.2`), page (`p.12`) or heading of everything you use, for the Source column.
- Tables, footnotes, appendices, pictures and "TBD" or "to be decided" notes matter. Read them too.
- **Reviewer comments** (a `## Reviewer comments` section at the end of a Word file's text) are often open points, such as "TBD - confirm with accounts". Treat each one as a possible question.
- If a part can't be read, name it in the summary and add an open question about it.
