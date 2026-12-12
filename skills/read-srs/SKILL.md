---
name: read-srs
description: Step 2 of sam. Reads the project's SRS (PDF, Word or md) and turns it into modules with 3-letter codes, numbered features linked to the business rules, measurable non-functional requirements, a short, filtered list of unclear or missing points to ask the client, and a coverage check that nothing in the SRS or step 1 was missed. Without an SRS, builds the same files with the user. Use after /sam:learn-domain.
argument-hint: "[path to SRS, optional]"
disable-model-invocation: true
model: sonnet
effort: high
---

# Step 2: Requirements

Goal: turn the SRS into a clean, numbered list of **what the system must do**, and find what is **unclear or missing** before anyone designs anything. Finding the gaps early is the most valuable part of this step.

## Before you start

1. **Check first, before reading anything else**, so that a blocked run costs little: read `docs/project.md`. If it is missing or has no `## Step Progress` table, say "sam isn't set up here yet. Run `/sam:init` first." and stop. If step 1 isn't ✅ Done, say "This step needs step 1 (Domain knowledge) to be approved first. Run `/sam:learn-domain` to finish it." and stop.
2. Read `${CLAUDE_PLUGIN_ROOT}/shared/rules.md`, `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md` and `${CLAUDE_PLUGIN_ROOT}/shared/reading-documents.md`. Follow them all the way through. sam's folder is `${CLAUDE_PLUGIN_ROOT}`: where a shared file says `<sam folder>`, use this path.
3. Read everything in `docs/domain/`, and `docs/requirements/open-questions.md` if it exists. Use the glossary's words, the entities and the `BR-`/`LR-` rules.
4. If sam's `docs/requirements/modules.md` already exists, this is a **re-run**: follow rules §7. The "Read so far" line of `srs-coverage.md` shows how far the reading got (with no SRS: the modules already in `modules.md`). The work is finished when it says "All", the "Step 1 check" table is filled in, and the "Review" line is ✅.
5. Set step 2 to 🔄 Working in `docs/project.md`.
6. Tell the user (rules §9): "⚙️ Step 2 runs on Sonnet with high effort: careful reading of the SRS. Its reviewer runs on Opus, because every later step builds on the requirements."

## 1. Read the SRS

- Find and read it as `reading-documents.md` explains. The user may have typed a path after the command: `$ARGUMENTS`. If step 1 already chose it, `reading-documents.md` §1, item 2 says how to reuse its text and check it for changes.
- If this SRS is different from the one step 1 used (or step 1 had none), tell the user that step 1 may need a re-run if the new SRS changes the picture of the business.
- **Go part by part** (`reading-documents.md` §4). In each part, note every requirement-like sentence ("shall", "must", "should", "will", "can", "may", "needs to"), and every list of functions, table of fields, report list, screen mention, picture, footnote and reviewer comment.
- **Save as you go** (rules §7). First create the files of sections 2–5 from the templates. Then, after each part, save in this order: its questions and new business rules; its features, NFRs and new glossary words; the links back (the rules' "Applies to", the questions' "Related"); its rows in `srs-coverage.md`; last, the "Read so far" line. Then tell the user in one line how far you got, for example "Read §3.2 Fees (pages 9–11 of 16): 12 features, 4 questions." The checks that need the whole SRS (the checklist across all modules in section 4, and the "Step 1 check" in section 5) come at the end.
- Each **assumption or dependency** the SRS states (something the client must provide, or that must be true, such as "the client provides the SMS account") is the SRS's own statement, not a guess: write it as an NFR in the category it belongs to (often Integrations or Constraints), with its SRS Source. Ask only what it leaves open, such as who arranges it and by when, and only if that changes the plan (rules §10, rule 1). Ask to: the person in "Who decides on the client side" (`overview.md`) who owns that area.

### No SRS?

Tell the user you'll build the requirements together. Then:

1. Suggest a list of modules from `docs/domain/` (its main processes and entities, and the "Notes for step 2"), plus the basics (section 2). Ask the user to confirm, add or remove.
2. For each module, show the features you'd expect (from `docs/domain/` and what is usual for this kind of business) in a small table marked *suggested*. Ask (AskUserQuestion, header `Features`): **Keep these** / **Change some**. Write only the features the user keeps. Ask once, for the whole system, about what it does by itself (reminders, reports, exports).
3. Non-functional requirements: for each category in section 3, offer a usual target as the first option (for example "Pages open in under 3 seconds"), then **Decide later**, and **Not needed** where it fits (data migration, integrations). Ask about 4 categories per AskUserQuestion call. An accepted target gets Source `User`. Only **Decide later** becomes a question.
4. Without an SRS, the user usually decides. In section 4, offer to answer the 🔴 High questions right away, and use **Later — I'll decide** instead of **Later**. Ask to = the user's name, unless they name a client.
5. The Source of everything is `User`. In section 5, write only the "Step 1 check".

## 2. Modules and features → `docs/requirements/modules.md`

Use `${CLAUDE_SKILL_DIR}/templates/modules.md`.

- Group the requirements into **modules**, the big parts of the system. Give each a unique 3-letter code that is easy to recognise (`APT` for Appointments, `BIL` for Billing).
- **The basics** that SRSs often forget get their own modules: `USR` (Users & login: login, logout, forgot/change password, profile, user management), `MST` (Masters: lists such as cities and categories) and `SET` (Settings). Dashboards go in the module they belong to. When the SRS doesn't mention them, add them as features marked "(assumed)" (rules §2, rule 7), with the Source `Assumed (Q-NN)` and one 🟠 Assumed question for all of them, with a numbered item per module (rules §10, rule 3). When that question is answered, the Source becomes `Q-NN`.
- Under each module, list its **features**: `F-<MODULE>-<NN>`, a short name, a simple description, who uses it (role names as the SRS says them; step 3 defines the roles properly), the priority, the links and the source. If the SRS numbers its requirements, keep its number in the Source (`conventions.md` §4). If it already gives its modules 3-letter codes, use them.
- **Who does it.** Write a role in "Used by" only when the SRS names who does this action in the new system. Sentences with no doer ("the stock will be updated", "the refund is approved") don't say it: don't copy who does it on paper today. Write the likely role with "(assumed)", and put all the guesses in one 🟠 Assumed question under General, with a numbered item per action: "Who does each of these in the new system? Our guesses are in brackets. 1) allot a batch (F-BAT-03: Office), 2) …" (rules §10, rule 3). Who may approve, refund, cancel, waive, delete or see other people's records is a decision, not a guess: write `(not decided: Q-NN)` in their "Used by", and put them in one ⏳ Pending question for the person who decides (rules §10, rule 2). Step 3 builds the roles from both.
- **Priority.** Trust the SRS's words only if it defines them (often in a "Conventions" section) or clearly mixes "shall" and "should" on purpose. Then "shall", "must" and "will" → Must · "should" → Should · "optional", "nice to have", "if possible" and "desirable" → Could. "Can" and "may" that say what a person is allowed to do ("The patient can cancel") are **Must**, not Could; "may" about something the system might do is a question. If the SRS doesn't use these words on purpose, mark the features Must and add one 🟡 Medium question that lists the features you think could be Should or Could. Items marked "future", "phase 2" or "later" go to Out of Scope, with one question to confirm them.
- **One feature = one thing a user can do, or one thing the system does by itself.** Split vague verbs ("manage", "handle", "maintain", "process", "track") into the actions the SRS describes: add, edit, search, deactivate, approve, print, export. If it doesn't say which, ask (section 4, "Vague verbs").
- **Things the system does by itself are features too:** scheduled jobs, reminders and notifications, imports and exports, reports, and links to outside services (payment, SMS, email). Don't miss them.
- **Every link to an outside service** (a payment gateway, SMS, WhatsApp, email) needs its **failure cases**: it fails, it doesn't answer or stays pending, it happens twice (paid twice, sent twice), it is reversed (a refund, a payment the bank takes back), and how the records are matched with the service's records each day. Write each case the SRS describes as a feature or an "(assumed)" behaviour. A case it doesn't describe, such as a daily match with the service's records, goes into the service's question, not into a feature: a feature needs a source, and its Source is never only a question (rules §2, rule 7). Put a service's cases into one question, with a numbered item per case (rules §10, rule 3). A payment's failure cases are money decisions: ⏳ Pending, never 🟠 Assumed (rules §10, rule 2).
- **Links.** In each feature's Links column, list its `BR-` and `LR-` rules, the NFRs that name it, and its `Q-` questions. Link both ways (rules §2, rule 2): add the feature ID to each rule's "Applies to" in `docs/domain/business-rules.md` and `docs/domain/legal-rules.md`, and to each question's Related column.
- **Rules inside requirements.** Limits, deadlines, calculations, "only", "cannot" and who approves are business rules. When no `BR-` states one yet, add it to `docs/domain/business-rules.md` as a new row after the highest ID, with its SRS Source. This adds to step 1's file without reopening it (rules §7).
- **Notes for step 2.** Turn every line of the "Notes for step 2" table in `docs/domain/overview.md` into a feature, an NFR or a question.
- **Out of scope:** list what the SRS says won't be done, and anything the client agrees to drop. If only the user decided to drop something, add a question to confirm it with the client. Never drop a requirement silently.

## 3. Non-functional requirements → `docs/requirements/non-functional.md`

Use `${CLAUDE_SKILL_DIR}/templates/non-functional.md`. Number them `NFR-NN`.

- **Links:** an NFR names its rules and features in its Requirement or Source, and its questions in the Question column. Each of them names the NFR back (rules §2, rule 2).
- Every NFR needs a **measurable target**. If the SRS only says "fast" or "secure", write the requirement with the target `(not defined)`, and add a question that proposes a concrete target, for example: "Should pages load in under 2 seconds with 200 users online?"
- Go through **every category below**. If the SRS says nothing about a category, write a common target marked "(assumed)", for example "Backup every night, kept 30 days, restore within 4 hours (assumed)". Put all the assumed targets in **one** 🟡 Medium question, with a numbered item per target and its NFR ID: "We'll use these targets unless you say otherwise: 1) … (NFR-04), 2) …" (rules §10, rule 3). Ask a separate question only where the answer changes the cost a lot: 24×7 uptime, peak users online, the country where the data must be kept, offline use, and a phone app instead of the website in the phone's browser. These are requirements, not design choices: ask them.

| Category | What to look for |
|---|---|
| Performance | How fast pages, searches and reports must be |
| Capacity | Number of users, users online at the same time, how fast the data grows. The number of users isn't the number online at the same time: unless the SRS gives that, it is a question |
| Availability | Working hours, uptime, maintenance windows |
| Security | Login, password rules, sessions, audit trail (which changes are recorded, who can see them, how long they are kept), HTTPS everywhere, personal data encrypted when stored, how national ID numbers (such as Aadhaar) are stored and masked, and who checks the user accounts and their rights, how often |
| Privacy and legal | Personal data, consent, how long data is kept, where it is stored (in India?) (link the `LR-` rules) |
| Backup and recovery | How often, how long backups are kept, how fast data can be restored |
| Devices and browsers | Desktop or mobile. On a phone: an app from the Play Store or App Store, or the website in the phone's browser? Which screens must work on a phone, and for whom? Which browsers? Slow or no internet (must it work offline?) |
| Usability and language | Languages, accessibility (the basics in `docs/standards/design-system.md`), training |
| Localisation | Currency, time zone, date and number formats |
| Integrations | SMS, email, payment and other systems: which provider, who pays |
| Data migration | Old data that must be moved into the new system |
| Support and maintenance | Logs, monitoring, who fixes problems |
| Constraints | Technology, hosting (the client's own computer, or a hosting service?), existing systems, a deadline or a budget that the SRS fixes. Don't work out the hosting from other facts: if the SRS doesn't say, ask. Compare them with `docs/project.md` and `docs/standards/`: a clash is a question (🔴 High if it changes the stack, the database or the hosting), listed under "Please check first" with the fix: run `/sam:init` and choose **Change a setting** |

## 4. Find what's unclear or missing → `docs/requirements/open-questions.md`

If the file doesn't exist yet, create it from `${CLAUDE_PLUGIN_ROOT}/shared/templates/open-questions.md`.

Go through this checklist for **every module**. Each problem is a *candidate* question.

| Look for | Example |
|---|---|
| Vague words without a number | "quickly", "large", "user-friendly", "secure", "real-time", "etc.", "and so on" |
| Vague verbs | "manage", "handle", "maintain", "process", "track": which actions exactly (add, edit, delete, approve, print, export)? |
| Placeholders | "TBD", "to be decided", "later", "as required", empty table cells |
| Missing *who* | "The fee is approved": approved by whom? Every sentence with no doer ("will be updated", "is sent") needs a role in the new system (section 2, "Who does it") |
| Missing *when* | Cancel until when? Reminder how early? When does it expire? |
| Missing *what if* | The student leaves halfway? The same entry twice? An outside service fails, doesn't answer, or runs twice (section 2)? |
| Missing numbers and limits | Maximum per day, minimum amount, how many at once |
| Missing calculations | How is the fee, discount, fine or tax calculated? How is it rounded? |
| Contradictions | Two sections, or a section and a table, that say different things |
| Words not defined | Terms not in the glossary, or used with two meanings |
| Missing data details | Which fields? Which are required or unique? |
| Missing data scope | Which records each person sees: all, own branch, own class, own patients, or only their own entries? One company or several? Can old years still be edited? |
| Missing permissions | Who can see, change, delete or approve |
| Corrections and reversals | Can a saved, approved, paid or sent item be edited, cancelled or undone? By whom, and until when? What happens to money, stock and messages already sent? |
| Exceptions | Can the rule be broken in a special case? Who allows it, and is it recorded? |
| History | Must old values be kept? Who can see who changed what, and when? |
| Keeping and deleting | How long is each kind of record kept? What happens when a person leaves or asks for deletion? (see the `LR-` rules) |
| Numbers and periods | The format of receipt, invoice or roll numbers; does it restart each financial year (April–March)? Year-end closing? |
| At the same time | Two people take the last slot, seat or item, or edit the same record, at once |
| Missing notifications | Who is told, how (SMS, email, app), when, and with what text |
| Missing reports | Which reports, which filters, who sees them, which export format, and any report, register or return the law requires (see the `LR-` rules) |
| Missing money flows | Refunds, partial payments, instalments, receipts or tax invoices (GST, VAT; GST only where an `LR-` rule says it applies), credit notes for cancelled or returned items, and the invoice number series |
| No way to check | What must the report show? When is a payment "successful"? What result proves the feature works? |
| Missing basics | Login, logout, forgot/change password, profile, user management, master lists (cities, categories …), settings, dashboards. If the SRS says nothing about one, add it as section 2 says ("The basics") |
| Old data | Is there existing data to bring in? |
| Clashes with step 1 | Requirements that break a `BR-` or `LR-` rule. Where step 1 already recorded the user's correction (Source `User (SRS … says …)`), follow step 1 and don't ask again |
| Step 1 not covered | Every entity (create, find, change, close), every stage change, every process in `overview.md`, and every `BR-`/`LR-` needs a feature or NFR, an Out of scope row, or a question. Missing actions become one question that proposes them, with a numbered item per action, not features (rules §2, rule 7; rules §10, rule 3). An `LR-` duty with no feature becomes a feature marked "(assumed)", Source `LR-NN`; confirm all of them in one 🟠 Assumed question, with a numbered item per duty |

**Filter the candidates before you write them:**

1. Ask only if the answer changes a feature, a rule, the data, money or a legal duty. If a common, safe answer exists that experts would agree on (passwords of at least 8 characters, receipts as PDF), write it into the document with "(assumed)" and record it as a 🟠 Assumed question, not ⏳ Pending. A business decision stays ⏳ Pending, even when a usual answer exists and the list is long: money, tax, who approves, the business's own limits and deadlines, what a report shows, which messages go out (rules §10, rule 2). Technical targets are not business decisions (section 3).
2. Merge the same doubt from several modules (such as "who approves?") into one question, linked to every feature it affects. Merge questions of the same shape into one, with numbered items, also into an open one from step 1 (rules §10, rule 3).
3. Group the questions by module: one `## <CODE> — <Module>` section per module, plus `## General` for the whole system. Move each earlier question that belongs to one module from General into its module's section, with the same ID. Rows stay in ID order (`conventions.md` §4).
4. Keep the list short: about **40** ⏳ Pending questions in all, step 1's included (rules §10, rule 6). Give the count by priority and by "Ask to" in the summary.

How to write good questions:

- **Specific and easy to answer.** Offer options when you can, at most 3, so they fit AskUserQuestion: "Can a parent pay fees (a) in full only, (b) in up to 3 instalments, or (c) any amount at any time?"
- Say in a few words **why it matters**: what it changes in the system.
- **Link it:** feature IDs, `BR-`/`LR-` IDs and the SRS section. Add the question's ID to each linked feature's Links column (for an NFR, its Question column).
- **Ask to:** the person or role from "Who decides on the client side" in `overview.md`. Legal and tax questions go to the business's own lawyer or CA if `overview.md` names one, otherwise to `Expert (lawyer or CA)`.
- **Priority:** 🔴 High = the screen or database can't be designed without the answer, or a wrong guess has legal or money risk · 🟡 Medium = it changes details · 🟢 Low = it can be decided later.
- Don't ask what the SRS, step 1, the user or the setup already answers (rules §10, rule 1). Don't ask about technology or design choices (later steps decide those), unless the SRS itself fixes one: then it is a Constraints NFR.
- One question = one decision, or one decision per numbered item (rules §10, rule 3). Don't combine two different questions in one.
- Don't repeat a step 1 question. Number after the highest existing `Q-` ID. Raised in: `Step 2`.

**Answering now.** Offer the ⏳ Pending and 🟠 Assumed questions, saying whom they are for (rules §10, rule 8). Ask (AskUserQuestion, header `Questions`): "There are N open questions: M for you, and the rest for <the people, with their counts> (H high priority). You may know some of the others' answers too. Answer some now?" Give the count of every person in "Ask to", for example "66 open questions: 7 for you · 41 for the Director · 6 for the CA · 12 for others (9 high priority)" → **Yes, high priority first** / **Later**.

- On **Yes**: ask 🔴 High first, the user's own questions before the others', up to 4 per AskUserQuestion call, from any module. Start the text of another person's question with "For <person>:". Use the question's ID as the header (`Q-07`), and its own options (at most 3) plus **Skip** as the options; any other answer comes through Other. A question with numbered items: rules §10, rule 5. When its items carry our guesses, ask "Are all our guesses right?" first; otherwise ask each item as its own question, with a header such as `Q-50 · 1`. Never show the items of a question as one long list of (a)/(b)/(c) options. A skipped question stays as it was; if the user says who will find out, note it as rules §1 says. If the user skips all of one person's questions in a round, ask once whether to skip the rest of that person's. After the 🔴 High ones, ask once whether to go on with the 🟡 Medium ones. Stop whenever the user says.
- For each answer: write it in the Answer column and set ✅ Answered. Update the features, NFRs or `BR-` rules it affects: replace the "(assumed)" text, and set their Source to the question's ID. End the answer with "→ applied to <IDs> on <date>". If only some items of a question were answered, follow rules §10, rule 4. An answer given for another person says who gave it (rules §10, rule 8).

## 5. Coverage check → `docs/requirements/srs-coverage.md`

Prove that nothing in the SRS or in step 1 was missed. Use `${CLAUDE_SKILL_DIR}/templates/srs-coverage.md`.

- **One row per requirement:** per numbered requirement when the SRS numbers them (`FR-07`), otherwise per requirement sentence (quote its first words). Neighbouring sentences that went to the same IDs may share a row.
- A section with no requirement sentences gets one row: "No requirements (background)".
- Add a row for every picture, diagram, embedded table, footnote and reviewer comment.
- "Went to" is: feature IDs, `NFR-`, `BR-`, `LR-` or `Q-` IDs, "Out of scope", or "No requirements (background)". A requirement row without an ID means something was missed: go back and fix it.
- At the top, write the totals: rows, rows placed (they went to an ID or to Out of scope), rows that couldn't be read (each with a `Q-` ID), and background rows.
- Fill in the **Step 1 check**: every entity, stage, process and `BR-`/`LR-` from step 1, and what covers it (section 4, "Step 1 not covered").

No SRS: write only the "Step 1 check", and say so in the summary.

## 6. Self-check before showing the user

- [ ] Every module has a unique 3-letter code, and every feature ID matches its module.
- [ ] `srs-coverage.md` has a row for every requirement, picture, footnote and comment, every requirement row is placed (an ID or Out of scope), and "Read so far" says "All".
- [ ] Every entity, stage, process and `BR-`/`LR-` from step 1 has a row in the "Step 1 check".
- [ ] Every rule-like sentence in the SRS is a `BR-` row, and every `BR-`/`LR-` that applies to a feature is in its Links column, linked both ways.
- [ ] Every line of "Notes for step 2" became a feature, an NFR or a question.
- [ ] Automatic features (jobs, notifications, reports, exports, integrations) are listed, and every outside service has its failure cases.
- [ ] Every "Used by" role is named by the SRS for that action, or marked "(assumed)", or is `(not decided: Q-NN)` for who may approve, refund, cancel, waive, delete or see others' records.
- [ ] Every NFR category was considered: each has a measurable target, an "(assumed)" target, or a question.
- [ ] Every question is specific, linked and prioritised, with no duplicates, and follows rules §10: nothing already answered is asked, no business decision is 🟠 Assumed, and questions of the same shape are one question with numbered items, also across steps. There are about 40 ⏳ Pending at most in all (rules §10, rule 6), or the summary says why there are more.
- [ ] The glossary's words are used consistently. New business words were added to `docs/domain/glossary.md`, with a Source and a Change History row (`Step 2`).
- [ ] Nothing was invented: every feature and NFR has a Source, every assumption has its 🟠 Assumed question (`Assumed (Q-NN)`), an open decision says `(not decided: Q-NN)`, and a bare `Q-NN` Source is used only for an answered question.
- [ ] `check_links.py` lists no problems (rules §2, rule 2).

## 7. Review by a second agent

The maker is never the checker (rules §2, rule 4). Run this at the end of a first run and of **Check everything again**:

1. Start the reviewer with the Agent tool, `subagent_type: "sam:read-srs-reviewer"` and `run_in_background: false`, and wait for its report (rules §9). It sees nothing of this chat, so give it in the message: the project folder, sam's folder (`${CLAUDE_PLUGIN_ROOT}`), and the path of the SRS text copy (or "No SRS").
2. It returns a table of problems. Fix each real one in the files. Before you set aside a 🔴 finding, open the SRS yourself; for each one you don't change, keep a short reason for the summary.
3. If you changed links, run `check_links.py` again.
4. Write the result in the "Review" line at the top of `srs-coverage.md`: `✅ <date>: N problems found, N fixed`, plus "M not changed: <why>" if any.

If the reviewer can't be started, write `✅ <date>: not reviewed (no second agent)` in that line, and say so under "Please check first".

## 8. Finish

Follow the approval protocol (rules §6). The counts line: modules, features (Must / Should / Could), NFRs, questions by status and priority, and the coverage totals. Among the other points, name the modules with their codes.

The step can be approved while questions are still open: they stay in `open-questions.md`, and later steps point to them. Say this when you ask for approval.

Next command, only after **Approve**: "Next: `/sam:map-users` — I'll list the user roles, what each can do and how many users there will be, and map how each thing moves from stage to stage (for example, Booked → Completed)."
