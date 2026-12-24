# Running a step again

Read this when a step's files already exist. A step that runs again never shows a menu: it reads where things stand and does what fits.

## 1. What to do

First, if answers to open questions came in, apply them (`answering-questions.md`). They come typed after the command (`/sam:init Q-03: (b)`), or as ✅ Answered questions in `docs/requirements/open-questions.md` whose Answer has no "→ applied" note yet. Then do the first row that fits:

| Where things stand | What you do |
|---|---|
| The user typed what to change after the command (`/sam:init the fee is ₹500 a month`) | That, and only that (section 3) |
| The SRS changed since sam read it (`reading-documents.md` §2), or the user asked to check everything again | Read the sources again and update the files (section 3), keeping all IDs and answers |
| The step is 🔄 Working and its work isn't finished (each skill says how to tell) | Continue where it stopped (section 2) |
| The step is 🔄 Working and its work is finished | Show the approval summary (`rules.md` §9) |
| The step is ✅ Done, and nothing above fits | Ask in plain text what to change, then change only that |

When nothing is left but the approval, don't read the SRS again, don't interview again and don't repeat the research. Run only the self-check items that use the docs files, `check_links.py`, and the quick check of whether the SRS changed (`reading-documents.md` §1, item 2).

## 2. Continue where it stopped

- Run `check_links.py` first. An UNKNOWN ID means the last save was cut off: redo the work after the "how far" line from the sources, not from half-saved rows.
- Go on from the "how far" line the skill keeps. Don't redo the parts before it.

## 3. Update, don't start over

- Read the step's files first, then update them.
- **Keep IDs stable.** Never renumber or reuse an ID. A new item takes the next free number. A removed item stays in its table: write `❌ Removed: <reason>` in its Source column, and strike through its other cells (`~~F-APT-03~~`).
- Keep the answers to questions that were already answered.
- Every file you change gets today's date as its `Last updated`, and one Change History row for this run, not one per save.
- **Changing an approved item.** If you change or remove an item of a step that is ✅ Done, set that step back to 🔄 Working, ask for approval again at the end, and name the later steps that use the item. For a screen, change its spec first: a built screen becomes ✏️ Spec changed.
- **Adding to an earlier step's file** doesn't reopen that step: a new glossary word, a new open question, a business rule found in the SRS, a link, a column or table a screen needs, or a higher priority for a question that turns out to matter more. Add a Change History row with this step as the Reason (`Step 3`), and name the additions in the approval summary. To change or remove an approved item, run that item's own step again.

## 4. Build: a screen that is already built

- **Its spec changed** (✏️ Spec changed): compare the spec with its Build Record (the spec version it was built from), and change only what the change touches. Never wipe the screen and start again.
- **A bug** (it doesn't do what its spec says): add it to the spec's Bugs table, fix it, and run the tests again.
- **A new design level:** rework only its look. Its data, endpoints and tests stay.
- **Code changed by hand** that now disagrees with its spec: stop and ask which one is right, then bring the other in line (`rules.md` §6).
- **Before you change its code**, for any of these, set the Review in its Build Record back to `—`: the change is then reviewed, also when this run stops first.
