---
name: list-screens
description: Step 4 of sam. Lists every screen the new system needs, one md file per screen (purpose, who can open it, the records it shows, the main fields, buttons, role differences, rules, messages and navigation), the things that aren't screens (messages, automatic jobs, documents, links with other systems), and each role's menu, from the features, the permissions and the workflows. Use after /sam:map-users.
disable-model-invocation: true
model: sonnet
effort: high
---

# Step 4: Screen list

Goal: list **every screen the new system needs**: who can open it, what it shows and what each role can do there, before anyone designs the database, the APIs or the mockups. Steps 5–8 work screen by screen from these files.

## Before you start

1. **Check first, before reading anything else**, so that a blocked run costs little: read `docs/project.md`. If it is missing or has no `## Step Progress` table, say "sam isn't set up here yet. Run `/sam:init` first." and stop. If step 3 isn't ✅ Done, say "This step needs step 3 (Users & workflows) to be approved first. Run `/sam:map-users` to finish it." and stop.
2. Read `${CLAUDE_PLUGIN_ROOT}/shared/rules.md`, `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md` and `${CLAUDE_PLUGIN_ROOT}/shared/reading-documents.md`. Follow them all the way through. sam's folder is `${CLAUDE_PLUGIN_ROOT}`: where a shared file says `<sam folder>`, use this path.
3. Read `docs/domain/` (glossary, entities, business rules, legal rules), `docs/requirements/` (modules, non-functional, open questions, SRS coverage), `docs/roles.md` and everything in `docs/workflows/`. Use the glossary's words.
4. In the SRS text copy (`docs/requirements/srs/`), read the parts that describe screens, forms, reports, dashboards, menus and messages. `srs-coverage.md` shows where they are. Don't read the rest again.
5. If sam's `docs/screens/_index.md` already exists, this is a **re-run**: follow rules §7. Its "Done so far" line shows how far the work got. The work is finished when it says "All" and the "Review" line is ✅.
6. Set step 4 to 🔄 Working in `docs/project.md`.
7. Tell the user (rules §9): "⚙️ Step 4 runs on Sonnet with high effort: turning every feature, permission and workflow into screens. Its reviewer runs on Sonnet too."

**Save as you go** (rules §7). First create `docs/screens/_index.md` from `${CLAUDE_SKILL_DIR}/templates/screens-index.md`. Save after each part: the screen plan, each interview round, each module's screen files, the "Not screens" table, the menus. Then, last, update the "Done so far" line, for example "Plan · Interview · Screens: ADM, BAT, FEE · Not screens · Menus". While the work goes on, `check_links.py` lists REACH, SCREEN and UNKNOWN problems for the parts not done yet: that is expected. At the end there must be none.

## 1. Plan the screens → `docs/screens/_index.md`

Work module by module, in the order of `modules.md`. Write the plan into the index's Screens tables first, every screen 📝 Draft. The screen files come in section 3.

- **Start from the features.** Every feature that a role may use (a ✅ or a ? in the permissions tables of `roles.md`) is used on a screen, unless it isn't a screen (see "Not screens").
  - **A feature only the system does** (all —) needs no screen, and is never in a screen's Features (`check_links.py` reports it: OPEN). Name it in a button's "What happens", or list it under "Not screens".
  - **A feature nobody has asked for yet:** its Source is only `(not decided: Q-NN)`, because whether the business wants it at all is still open. It gets no screen: list it under "Not screens", with "Waits for Q-NN" as how it is handled (rules §2, rule 7).
- **Group the features into screens.** Don't make one screen per feature. A screen does one main job on one kind of record: finding records and acting on them is a **List**, adding or changing one record is a **Form**, one record with its moves is **Details**. Put features on the same screen when the same roles use them on the same records, such as search, filter and export on a list. Split a screen when its roles or its records differ, or when it would do two jobs that have nothing to do with each other. The other kinds: **Dashboard** (a role's numbers and to-do lists), **Report** (totals over time), **Wizard** (a long form in several steps), **Other**.
- **Same records, another view: the same screen.** Before you add a screen, look for one that already shows the same records to the same roles. A report that is a list with other filters or totals, a "low attendance" report that is one column of the attendance list, two forms that send the same kind of message, two pages of settings, and a record's documents (a tab of its Details) are one screen, with filters, tabs or an export. Make a separate screen only when the roles, the records or the job differ.
- **Workflows:** each move that a role makes (`docs/workflows/`) is a button on the screen that shows the record in that stage, usually its Details or List screen. A `System` move isn't a button, but the stage it leads to shows on the screens.
  - **A move under "Not decided"** in its workflow file isn't decided: if its feature is on the screen, its button's "What happens" is `(not decided: Q-NN)`, with no stages, results or fields you made up.
- **The screens people forget.** Check each of these:
  - **The basics:** login, logout, forgot and change password, the user accounts, the master lists (the short lists to choose from, such as courses or payment modes) and the settings. Step 2 added them as features in `USR`, `MST` and `SET`, so they get screens like any feature. A basic that step 2 missed: add it as rules §2, rule 7 says, with its feature in its module in `modules.md` (and the module's feature count), its row in the permissions tables of `roles.md` and its screen, each marked "(assumed)", and add it as a numbered item to the 🟠 Assumed basics question (rules §10, rule 3).
  - **A home screen for each role:** what the role sees first after login. Its dashboard when the sources give one; otherwise its main list.
  - **Dashboards, reports and "My profile" that no source asks for** are not basics: propose them in one question, a numbered item each, instead of adding them (rules §2, rule 7).
- **Not screens:** messages (SMS, WhatsApp, email), automatic jobs, documents with their own layout (a receipt, a certificate, an ID card) and links with other systems (a payment gateway, accounting software). List each under "Not screens", with its features and how it is handled. Each feature that only the system does goes there, unless a button's "What happens" names it. When a role starts one of them from a screen (print, export, send again), it is also a button on that screen.
- **Who can open:** the roles that may use at least one of the screen's features (✅, or ? with its question), or that need its records for their work. `Anyone` for a screen used before login; `Every role` for one that every logged-in user has.
  - **Only roles that may see its records.** A role whose cell in "Who sees what" is — for a record the screen shows can't open it, even with a ? for one of its features. Leave it off, and write one line in Role Differences: "<Role>: not on this screen: Who sees what gives them no <record> (Q-NN decides <feature>)". Do the same on every screen.
  - A role whose cell is ? may open it. Role Differences says which records wait for which question, and the role gets no money, approval or delete button on a guess.
- **IDs and names:** `SCR-<MODULE>-01`, `02`, … in each module (`conventions.md` §4). Name each screen as its users would, in the glossary's words and Title Case: "Fee Payment List", "Take Fee Payment". Its file is named after its ID and name, in lower case with hyphens: `SCR-FEE-02-take-fee-payment.md`.
- **Only what was asked** (rules §2, rule 7): a screen needs a feature behind it. A screen you think is missing becomes a question that proposes it.

## 2. Interview the user

Ask only what the sources leave open (rules §10, rule 1). One topic per round, as one AskUserQuestion call (rules §1). Skip a topic when nothing is left to ask.

1. **The screen list:** show it module by module, one line per screen: "SCR-FEE-01 Fee Payment List (Accountant, Director): find payments, cancel, refund". Ask (header `Screens`): "Is anything missing, or is there a screen you don't need?" → **Looks right** / **Something is missing or wrong**. In the same round, ask the question that proposes the screens no source asks for (rules §10, rule 5).
2. **Questions:** the ones this step raised, and the open ones that decide a screen (who may press a button with a ?, a business limit a field needs). Offer them as `read-srs` does, saying whom each is for (rules §10, rule 8).

- After each round, write the answers into `docs/screens/_index.md` and `open-questions.md`, then update "Done so far".

## 3. Write each screen → `docs/screens/`

One file per screen, from `${CLAUDE_SKILL_DIR}/templates/screen.md`. The file and its index row always have the same Who can open, Features and Status.

**One module at a time.** This is the longest part of the step, and a long chat gets shortened (older details are lost). So write one module, then save its files, its index rows and "Done so far" (`Screens: ADM, BAT`). Start each module from the files (its features, permissions, workflows and its index rows), not from what you remember of earlier modules, and don't read back the files you already wrote unless you change them. Then a usage limit or a shortened chat loses nothing.

- **Basic Info:**
  - **Features:** the features people use on this screen. Every feature in its Buttons table is here.
  - **Records:** the kinds of record the screen shows, by their entity names in `entities.md` (`—` if none, as on the login screen). Every role that can open the screen may see them: its cell in "Who sees what" isn't —.
  - **Device:** Desktop, Mobile or Both, from the devices of its roles in `roles.md`: Mobile or Both when one of its roles works on a phone, unless the sources keep it to the desktop.
  - **Status:** 📝 Draft. **Source:** where the screen comes from: the SRS places of its features, or the features themselves (`F-FEE-02`).
- **Purpose:** one or two lines: who uses the screen, and for what.
- **Fields, the main ones:** what people type or pick on a form, the columns and filters of a list, the numbers on a dashboard. Not every detail: the mockups (step 7) settle those.
  - Each field comes from a source, with its Source: the SRS's forms and reports, the entity's "Identified by" and "Key information" in `entities.md`, a `BR-` or `LR-` rule (a limit, a consent), or the formats in `docs/project.md`. The search and filters of a list (by name, by stage, by date) are part of its design: their Source is the list's feature. A field no source names becomes a question that proposes it (rules §2, rule 7).
  - **Type:** Text · Number · Money · Date · Time · Dropdown · Search (pick from a long list) · Checkbox · File · Phone · Email · Read-only; on a list, `Column` or `Filter: <type>`.
  - **Required:** Yes or No when the sources say. What identifies the record ("Identified by") is always required. When the sources don't say, and on a list's columns and filters, write `—`: the mockups (step 7) decide.
  - **Validation:** the rule that limits the value, with its ID ("at most 30 students: BR-12"), or a format from the setup (phone, date, money), or —. A business limit not decided yet: `(not decided: Q-NN)` (rules §4).
  - **Rule IDs:** copy each `BR-`, `LR-` and `NFR-` ID from its file, never from memory, and cite a rule only for what its own text says. A value that no rule sets gets the source that sets it, or a question.
  - **Personal data:** a field with sensitive personal data (health, national ID numbers such as Aadhaar, children's data) follows its legal rule. Say how it is shown (hidden from some roles, masked) and give the `LR-` rule.
  - **DB Column:** `—`. Step 5 fills it.
- **Buttons:** every action of the screen's features, and every workflow move made on this screen. For a move, "What happens" gives its stages (`Booked → Cancelled`) and what happens by itself, from the workflow file.
  - **Not every feature is a button.** A feature can be a field, a filter, a column or a tab. It needs a button only when pressing something does it: save, a stage move, send, print, export, or open another screen. Searching, filtering, choosing a batch or ticking a consent are fields. Don't add a button that repeats a field or the screen's first view, such as "Filter" or "Show report".
  - **Who sees it:** only the roles with ✅ for its feature. A role whose permission is ? is listed with `(not decided: Q-NN)`. Never show a money, approval or delete button to a role on a guess.
  - **Feature:** the feature the button uses; `—` for a button that only opens another screen.
  - **Rules:** the `BR-` rules checked when it is pressed.
- **Role Differences:** what changes between the roles that open it: which records each one sees (its row in "Who sees what": All, Own …), and the fields or buttons only some of them see. One role only: "None: only <role> opens it."
- **Business Rules:** each `BR-` rule that this screen's fields and buttons check, with a short text of a few words from `business-rules.md`. Leave out the rules every screen follows, such as how dates, money and names are shown: they live in the rules file, not in every screen.
- **Messages:** the success messages, one message for each rule that can stop an action, and what a list shows when it is empty. Plain words, in the glossary's words.
- **Navigation:** where it is opened from (the menu, another screen) and where its buttons and rows lead, by screen ID and name. When screen A's "Goes to" names screen B, B's "Comes from" names A, and the other way round: `check_links.py` checks this (NAV). Name a screen on these two lines only when it really leads there or comes from there.
- **Open Questions:** the questions of its features, fields and buttons that are still ⏳ Pending or 🟠 Assumed, by ID with their short text. A question that you raise about a screen has the screen's ID in its Related, not its features' IDs (those would need a link back in `modules.md`), and the screen lists it.
- Leave sections 9 and 11–14 as "Step N fills this".
- A screen with money calculations that fit together in a hard way (instalments, discounts, late fees and tax on one form) is hard work: you may move it up (rules §9).

## 4. Not screens and menus → `docs/screens/_index.md`

- **Not screens:** one row for each message, automatic job, document and link with another system, with its features, how it is handled (when it happens, by which rule, from which screen it is started), and its Source. A message whose text the business must decide (a fee reminder) has a question, not a text you made up.
- **Menus:** one `### <Role>` section under "Menus" for every role of `roles.md`, with the role's name as written there. Its home screen first, then its screens by module, each with its ID. Only screens the role can open; screens opened from another screen (Details, edit forms) aren't in the menu.

## 5. Self-check before showing the user

- [ ] Every feature that a role may use (✅) is on a screen that role can open, or under "Not screens". Every feature with only ? is on a screen. Every feature only the system does is under "Not screens" or in a button's "What happens", never in a screen's Features. A feature whose Source is only `(not decided: Q-NN)` has no screen.
- [ ] Every workflow move made by a role is a button, with the move's feature, on a screen that shows the record in its From stage. A move under "Not decided" has no stages or results you made up.
- [ ] The basics have screens; every role has a home screen and a menu. No screen, field or button that no source asks for, except the basics marked "(assumed)".
- [ ] No two screens show the same records to the same roles with only another filter or view. No button only repeats a field or a filter.
- [ ] Every button is shown only to roles that may use its feature, and every role that can open a screen may see its records. A role left off for that reason has its line in Role Differences, the same way on every screen. The role differences follow "Who sees what". Buttons whose roles aren't decided say `(not decided: Q-NN)`.
- [ ] Every field has a Source. Undecided business values say `(not decided: Q-NN)`. Sensitive personal data follows its legal rule. Every rule ID was copied from its file and says what it is cited for.
- [ ] Each screen file has the same Who can open, Features and Status as its index row, and its file name starts with its ID. "Goes to" and "Comes from" agree.
- [ ] The questions follow rules §10: new items went into open questions of the same shape, and there are about 40 ⏳ Pending at most in all (rule 6), or the summary says why.
- [ ] Every earlier file this step changed has a Change History row (`Step 4`) that names what changed.
- [ ] `check_links.py` lists no problems (rules §2, rule 2).
- [ ] "Done so far" says "All".

## 6. Review by a second agent

The maker is never the checker (rules §2, rule 4). Run this at the end of a first run and of **Check everything again**:

1. Start the reviewer with the Agent tool, `subagent_type: "sam:list-screens-reviewer"` and `run_in_background: false`, and wait for its report (rules §9). It sees nothing of this chat, so give it in the message: the project folder, sam's folder (`${CLAUDE_PLUGIN_ROOT}`), and the path of the SRS text copy (or "No SRS").
2. It returns a table of problems. Fix each real one in the files. Before you set aside a 🔴 finding, check its source yourself; for each one you don't change, keep a short reason for the summary.
3. If you changed screens, buttons or links, run `check_links.py` again.
4. Write the result in the "Review" line at the top of `docs/screens/_index.md`: `✅ <date>: N problems found, N fixed`, plus "M not changed: <why>" if any.

If the reviewer can't be started, write `✅ <date>: not reviewed (no second agent)` in that line, and say so under "Please check first".

## 7. Finish

Follow the approval protocol (rules §6). The counts line: screens, by kind; screens per role; items under "Not screens"; buttons whose roles aren't decided; and questions by status and priority. Among the other points, name the screens added as basics "(assumed)" and the screens proposed in a question.

The step can be approved while questions are still open: a button with `(not decided: Q-NN)` stays as it is, and later steps point to its question. Say this when you ask for approval.

Next command, only after **Approve**: "Next: `/sam:design-db` — I'll design the database tables from the entities, the rules and the fields of every screen."
