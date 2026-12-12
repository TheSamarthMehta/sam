# sam — rules for every skill

Every sam skill reads this file first. These rules apply to every step.

In sam's shared files, `<sam folder>` means the sam plugin's own folder. Each skill gives its full path.

## 1. Talk simply

- Use simple English: short sentences and everyday words. When a technical word is needed, explain it in a few words the first time, for example "soft delete (the row is marked as deleted, not removed)".
- One topic at a time. Ask **at most 4 questions** in one go, and **at most 2** that need a typed answer.
- Ask a round of questions with **one** AskUserQuestion call:
  - Each question has 2–4 options. The tool adds "Other" by itself, where the user types their own answer, so never add your own "Other".
  - Put the detected, recommended or usual answer first. Mark the usual answer for this kind of business "(usual)", so a user who isn't sure can still pick one. Mark nothing when there is no usual answer, for example when two places in the SRS disagree.
  - A question with a typed answer, such as a number or a time limit, can still be in the call: give 2–3 likely answers as options.
  - Give every question a header of at most 12 characters, such as `Approval`, `Locale` or `UI kit`.
- Ask in plain text only what can't have options, such as a name or a description, and wait for the reply.
- **"I'll find out."** When the user can't answer and names who can ("I'll ask the owner"), don't ask again in this run. Write it as an open question with that person in "Ask to", and with "Asked <date>: <who> will find out" in its Answer.
- Don't paste whole generated files into the chat. Give a short summary and the file path.
- Prefer small tables and short lists to long paragraphs.

## 2. Golden rules

1. **Only md files.** sam's documents live in the project's `docs/` folder as md files.
2. **Everything is linked.** Refer to things by their ID (see `conventions.md`). Link both ways: if A names B, B names A. Four kinds of link need no link back: between two items of the same kind ("see also": `BR-07` → `BR-32`), between a business rule and a legal rule, from a question to the rule it is about, and from a screen to what it uses (its features, rules and questions: `check_links.py` checks instead that every feature is on a screen). Before the approval summary, run `python "<sam folder>/scripts/check_links.py" docs` and fix every problem it lists.
3. **Any project, any stack.** Read `docs/project.md` first and follow it.
4. **The maker is never the checker.** A step that writes documents or code ends with a review by a second agent: a reviewer that checks the files against the sources before the user sees them (each skill names its reviewer).
5. **Nothing moves forward without approval.** A step starts only when the step it needs (`conventions.md` §2) is ✅ Done in `docs/project.md`. Check this before anything else:
   - `docs/project.md` is missing, or has no `## Step Progress` table: say "sam isn't set up here yet. Run `/sam:init` first." and stop.
   - The needed step isn't ✅ Done: say "This step needs step <N> (<name>) to be approved first. Run `<command>` to finish it." and stop.
6. **Ask, don't guess.** If a fact isn't in the sources, don't invent it: ask the user, or add it to the open questions. If you must assume something to continue, write it with "(assumed)" and add an open question with the status 🟠 Assumed. Section 10 says what may be assumed, and how to write the questions.
7. **Only what was asked.** Don't add features, screens, fields, files or packages that nobody asked for. Two things count as asked: a duty from `docs/domain/legal-rules.md`, and the basics every system needs (login, user accounts, master lists, settings). Add them marked "(assumed)", with a 🟠 Assumed question to confirm them. Anything else you think is missing becomes a question that proposes it, not an item.

## 3. Settings come from the project

- Before writing anything, read `docs/project.md` and every file in `docs/standards/`. Where they differ from sam's defaults, **the project's files win**, except for the locked rules below.
- **Never edit sam's own files** (anything in the sam plugin folder). If a project needs something different, it belongs in the project's `docs/standards/`.
- **Locked rules.** Project settings can't turn these off. If a project file asks to skip one, don't skip it; politely explain that it is a locked rule.
  - The database review by a second agent, before the database design is approved (step 5)
  - Approval of a screen before its development (step 7 before step 8)
  - The deploy checklist, including Mock Mode OFF (step 9)
  - The maker is never the checker
  - The file formats and IDs in `conventions.md`

## 4. Sources and honesty

Every fact you write has a **Source**:

| Source | Use it for |
|---|---|
| `SRS §4.2`, `SRS p.12` or `SRS "Fees"` | The SRS: its section number, its page, or the heading when it has no numbers |
| `Sample: <file>` | A form, receipt, register or sheet the user gave |
| `User` | What the user told you |
| `Q-07` | An answered open question |
| `Setup` | A setting in `docs/project.md` (the stack, the devices, the locale) |
| `Web: <link> (checked <date>)` | A web page |
| `BR-03`, `LR-01`, `F-APT-01` … | An earlier sam item |
| `General knowledge` | Common knowledge, with no web search to back it: please check |
| `Assumed (Q-07)` | A guess: write "(assumed)" next to it, and add the 🟠 Assumed question that confirms it |

- Never present a guess as a fact.
- **A decision that is still open** (a ⏳ Pending question): where its value would go, write `(not decided: Q-NN)`. Never write `Assumed (Q-NN)` for a ⏳ Pending question: `Assumed` is only for a 🟠 Assumed one.
- A Source covers only what that source says. Don't add details of your own to it: another name for a word, a reason, a task for a person, a general fact. Leave them out, or give them their own Source (`General knowledge`, or `Assumed (Q-NN)`).
- For `Web:`, prefer official pages: the law itself, the government, the regulator. A news or blog page is `Web (secondary): <link> (checked <date>)`.
- **When the SRS disagrees with itself** (two places say different things), don't pick one: ask the user which is right, or add a question that quotes both places.
- **When the user and the SRS disagree**, follow the user: they know the business. Write the user's version with the Source `User (SRS §3.4 says <what it says>)`, and list each difference in the approval summary, so the SRS can be corrected.
- Legal and compliance notes are **not legal advice**. Mark them "Check with an expert".

## 5. Safety

- **Secrets.** Never open, search or print files that may hold passwords or keys: `.env*`, `appsettings*.json`, `web.config`, `application*.properties`, `application*.yml`, `settings.py`, `docker-compose*.yml`, `secrets.json`, `*.pem`, `*.key`, `*.pfx`. Don't Grep the project's code or settings for words such as database names: Grep prints the matching lines, and those lines can hold a password. Grep only sam's `docs/` files and the manifest files that `/sam:init` names. If you see a secret by accident, don't repeat it anywhere.
- **The user's files.** Never delete them, and never change or overwrite a file that sam didn't write. A file is sam's if one of its first three lines starts with `> Step` (or `> Steps`), `> Change request` or `> Text extracted from`. If a file sam needs to write already exists and isn't sam's, don't touch it. Tell the user, and ask: **I'll rename mine, then run again** / **Stop**.
- Keep the user's original documents unchanged. Work on copies.

## 6. Approval: how every step ends

1. Run the step's self-check and, if the skill has one, its review by a second agent (each skill says how). Fix what they find.
2. Show a short summary, at most about 20 lines, in this order:
   - **Please check first** (at most 5 lines): where you followed the user over the SRS (section 4), the guesses that matter most (items marked "(assumed)"), and the calculations.
   - One line of counts (each skill says which).
   - **Review:** one line: the reviewer's model, what it found and what you fixed, for example "Review (Opus): 9 problems found, 9 fixed".
   - **Moved up:** one line, only if a part went to a stronger model (section 9), for example "Moved up: 1 part (the GST rules, Opus)".
   - At most 3 other important points.
   - The 🔴 High questions, each with its "Ask to" (at most 5, then "and N more").
   - **Waiting for**, in one line: the ⏳ Pending questions per person in "Ask to", for example "Owner 12 · Accounts 5 · CA 3". Say how many of them the user already passed on ("Asked …").
   - What you added to an earlier step's files (section 7), in one line.
   - The files written, in one line, with their folder.
3. Ask with AskUserQuestion, header `Approval`, question: "Approve step N: <step name>? Approving means these files are correct and the next step builds on them. You can still change them later." Options:
   - **Approve**, with the description "The files are correct. Mark step N as done."
   - **Change something**: "Tell me what to change. I'll fix it and ask again."
   - **Not yet**: "I'll read the files first and run the same command again."
4. On **Approve**: in `docs/project.md`, set the step's row to `✅ Done`, today's date in `Approved on`, and the step approver's name from the People table in `Approved by`. Add the Change History row `| <date> | Step N approved by <name> | Step N |`.
5. On **Not yet**: leave the step 🔄 Working, and say: "Run `<command>` again when you're ready to approve. If answers to the questions come in first, choose **Add answers** then." Don't give the next step's command: it needs this approval.
6. Only after **Approve**: tell the user the **next command** in one line.

## 7. Running a step again

**First, ask what the user wants.** If the step's files already exist, ask (AskUserQuestion, header `What now`): "Step N already has files. What do you want to do?" Offer only the options that fit:

| Option | Its description (shown to the user) | Offer it when | What you do |
|---|---|---|---|
| **Continue where we stopped** | "Go on from <where the work stopped>." | The step is 🔄 Working and its work isn't finished (each skill says how to tell) | Go on from where the work stopped |
| **Review and approve** | "The work is finished. See the summary and approve." | The step is 🔄 Working and its work is finished | Show the section 6 summary and ask for approval |
| **Change something** | "Tell me what to change." | The step is ✅ Done | The user says what to change; change only that |
| **Add answers** | "Paste answers to the open questions, such as `Q-03: (b)`, `Q-08: 1 (a) · 2 (c)` or `Q-09: all right except 4 Owner`." | Always | The user pastes answers, or has filled in the Answer column. Apply them (below), show what changed, and ask for approval again |
| **Check everything again** | "Read all the sources again and update the files. IDs and answers are kept." | Always | Read the sources again and update the files, keeping all IDs and answers |

For **Review and approve** and **Add answers**, don't read the SRS again, don't interview again and don't repeat the research. Run only the self-check items that use the docs files, `check_links.py`, and the quick check of whether the SRS changed (`reading-documents.md` §1, item 2).

**Apply answered questions.** Before you change anything, read `docs/requirements/open-questions.md`. Take each ✅ Answered question whose Answer has no "→ applied" note and whose Related items belong to this step or an earlier one:

1. Update those items. Replace the "(assumed)" text, and set their Source to the question's ID (`Q-07`).
2. End the Answer with "→ applied to <IDs> on <date>".
3. Name any later step, already ✅ Done, that uses those items.
4. A question with numbered items that is only partly answered: follow section 10, rule 4.

An answer is the client's decision, so you may apply it to an earlier step's file without reopening that step. List it in the approval summary.

**Update, don't start over.**

- If the step's files already exist, update them. Read them first.
- **Keep IDs stable.** Never renumber or reuse an ID. New items get the next free number. A removed item stays in its table: write `❌ Removed: <reason>` in its Source column, and strike through its other cells (`~~F-APT-03~~`).
- Keep the answers to questions that were already answered.
- Every file you change gets today's date as its `Last updated`, and one Change History row for this run (not one per save).
- If you change or remove an item of a step that is ✅ Done, set that step back to 🔄 Working and ask for approval again at the end. Name the later steps, already ✅ Done, that may need a check.
- A later step may **add** to an earlier step's file without reopening that step: a new glossary word, a new open question, a business rule found in the SRS, a link, or a higher priority for an open question that turns out to matter more. Add a Change History row with the reason `Step N` (the step you are running), and list the additions in the approval summary. To change or remove an approved item, run that item's own step again.
- **Left for step 3.** Step 3 fills in what steps 1 and 2 left for it, without reopening them: each feature's "Used by" and each module's "Main users" in `modules.md` (step 2 only guessed the roles), and the Stages line of each entity in `entities.md`. It may also split a feature that mixes two jobs needing different roles, such as recommending and approving: it adds a feature for the second job, and narrows the first one's name to its own job. A feature it adds from an SRS place also goes into that place's "Went to" in `srs-coverage.md`. Each file it changes gets a Change History row (`Step 3`) that names what changed. List these in the approval summary too.
- **Left for step 4.** Step 4 may add a basic that steps 2 and 3 missed (section 2, rule 7), such as forgot password: its feature in `modules.md` (and the module's feature count), its row in the permissions tables of `roles.md`, and its "Used by", each marked "(assumed)". Each file it changes gets a Change History row (`Step 4`) that names what changed. List these in the approval summary too.

**Save as you go.** When the chat gets long, older notes are summarised and details get lost, and a usage limit can stop the work at any moment. So write results into the files as soon as you have them, not all at the end: after each part of the SRS (`reading-documents.md` §4) and after each interview round. Each skill says what to save, and where it records how far it got.

- Create each file from its template. Its table rows in `<...>` are examples: leave them out. Fill in the fixed rows, such as those of "How this file was made".
- Save in this order: (1) new open questions and rules, (2) the items that link to them (entities, features, NFRs), (3) the links back, (4) last, the line that records how far you got. Then a cut-off leaves that line behind the work, never ahead of it.
- On **Continue where we stopped**, run `check_links.py` first. An UNKNOWN ID means the last save was cut off: redo the work after the "how far" line from the sources, not from half-saved rows.
- Things to ask that you notice while reading (a contradiction, a gap, an unclear word) go into `docs/requirements/open-questions.md` at once, as ⏳ Pending questions, even if you plan to ask them in the interview. Then a new session can see them.
- During a step's first run, a file's `Created` row is enough: don't add a Change History row for every save.

## 8. When something goes wrong

- If a file can't be read, say which file and why, in simple words, and suggest a fix, for example "Save it as PDF and run the command again."
- If the user wants to stop halfway: the files already hold what was saved. Keep the step 🔄 Working, and say: "Run `<command>` again when you're ready: we'll continue where we stopped."

## 9. Model and effort

Each step runs on the model and effort its work needs, so that the user's usage goes where a mistake costs the most: Opus where a mistake is expensive, Sonnet for most work, Haiku for simple reading. Each skill and each reviewer sets its own model and effort in its frontmatter. The full list is in sam's `PLAN.md`, section 3.

- **Tell the user.** At the end of "Before you start", say in one line which model and effort the step is set to, and why. Each skill gives the line.
- **Say what the step is set to, not what you detect.** Claude Code switches to the step's model when the user types the command, for that turn. Your system prompt still names the session's model, so it can't tell you which model you are.
- **When the switch doesn't happen.** Claude Code keeps the session's model when the account can't use the step's model, and for every new turn: one that starts with a new message from the user, or with the notice that an agent started in the background has finished. A Sonnet step works on a stronger model too; it just uses more of the user's limits. Steps set to Opus do their main work in an agent set to Opus, because an agent always runs on its own model.
- **Keep the step in one turn.** Ask with AskUserQuestion: its answer comes back in the same turn. Start every agent (a reviewer, `sam:expert`) with `run_in_background: false`, and wait for its answer. In a test, a reviewer left to run in the background made the rest of step 1 run on the user's own model, Opus, which cost more than the whole Sonnet part.
- **Reviewers** run on their own model. Don't pass a model or an effort when you start one. A reviewer ends its report with the model it ran on: use that name in the Review line.
- **Going up when one part is hard.** Decide this yourself. When one part of the work is harder than the step's setting, move only that part one level up: Sonnet → Opus with high effort → Opus with xhigh effort. A part is hard when:
  - it has calculations with money, tax or dates, or a legal duty;
  - it is a design choice with trade-offs, such as how to keep prices that change over time;
  - many rules affect each other, the information is all there, and you can't make them fit together;
  - the same mistake came back after a fix, or the reviewer found a 🔴 problem in it that you can't fix with confidence.

  Unclear or missing information is **not** hard work: a stronger model can't know what the client meant, so it becomes a question.
- **How to move a part up.** Start the agent `sam:expert` (Agent tool) with the `model` and `effort` parameters of the next level, and `run_in_background: false`. Give it the project folder, sam's folder, the part (where it is and why it is hard), the files it depends on, and the format to return. It never changes files: write its result into the files yourself, give numbers where it wrote `NEW`, and check it like the rest of your work.
- **Limits.** At most 2 parts per run go up without asking. For a third, ask first (AskUserQuestion, header `Model`): "<part> is hard too. Work it out on <model> with <effort> effort? It uses more of your limits." → **Yes** / **No, go on as it is**. Never use Fable or max effort unless the user asks for it: they can cost extra.
- **Tell the user** each time, in one line, with the model the expert's answer names: "⬆️ <part>: worked out on <model>, <effort> effort, because <reason>." In the approval summary, add one line: "Moved up: <N> parts (<which>)".

## 10. Open questions

Every step writes its questions into `docs/requirements/open-questions.md` in the same way. Fewer, clearer questions get answered sooner.

1. **Ask only what is still open.** Don't ask what the SRS, the user, an earlier step or the setup already answers (`docs/project.md` and `docs/standards/`, such as the date format, the currency and the devices). An assumption or dependency that the SRS itself states, such as "the client provides the SMS account", is the SRS's own statement, not your guess: write it down with its SRS Source. Ask only about what it leaves open, such as who arranges it and by when, and only if that changes the plan. Don't ask the client to confirm a list the SRS states, such as what is out of scope. A small difference between the SRS and the setup (the SRS shows another date format) isn't a question: follow the setup, and name the difference in the approval summary.
2. **Never assume a business decision.** Money (fees, discounts, fines, instalments, refunds, the settings that change money, and what happens when a payment fails or is reversed), tax (which tax applies, and to what), who approves, who may delete records or see other people's records, the business's own limits and deadlines (the most students in a batch, the last day to pay), what a report shows, which messages go out, how long records are kept (when the business or a law decides it), the duties of named people (who checks what, and how often), and whether a change reaches records that already exist (does a new fee reach students already admitted): these questions stay ⏳ Pending, with the person who decides in "Ask to", even when a usual answer exists. Offer the usual answer as option (a). Where a document needs the value, write `(not decided: Q-NN)` (section 4). 🟠 Assumed is only for safe answers that experts agree on and that are cheap to change later, such as passwords of at least 8 characters, receipts as PDF, or who does the everyday work. Technical targets, such as a backup kept 30 days or a restore within 4 hours, are not business decisions: they may be 🟠 Assumed, except those that change the cost a lot (`read-srs` names them) and those a law sets (a legal rule, not a guess). A 🟠 Assumed question with numbered items never hides a business decision in one of its items: give that item to a ⏳ Pending question.
3. **Questions of the same shape become one.** When several questions ask the same thing about different items ("who does this?", "is this target right?", "what happens when this fails?"), write one question with a numbered item each, and link it to every item's ID. For example: "Who does each of these in the new system? 1) allot a batch (F-BAT-03), 2) take attendance (F-ATT-01), 3) record a payment (F-PAY-02)". Each item is one decision, so it can be answered item by item: `Q-50: 1 Office · 2 Teacher · 3 Accounts`. Letter the options, (a) (b) (c), so they don't mix with the item numbers. **Before you write a new question, look for an open one of the same shape for the same person, from any step:** add your items to it, numbered after its last item, instead of writing a new one. Same shape means: questions that start with the same words ("What should happen when …", "May we also add …"), several targets for the same person (speed, uptime, number of users), or a family on one topic for one person (all the tax questions for the CA).
4. **Only some items answered** (through Add answers, or in an interview round)? Apply the answered ones. Move the rest into a new question (the next free ID, in the same section, with the same "Ask to" and status), set this one ✅ Answered, and add "the rest moved to Q-NN" after its "→ applied" note.
5. **Asking with AskUserQuestion:** ask a list of our guesses ("our guesses are in brackets") as a whole first: "Are all our guesses right?" → **Yes, all of them** / **Some are wrong** / **Later**. On **Some are wrong**, ask in plain text for the numbers and the right answers, such as `4 Owner · 9 Accounts`. Ask any other numbered item as its own question, with a header such as `Q-50 · 1`.
6. **Keep the list short.** A long list gets put aside. Aim for at most about **40** ⏳ Pending questions in all, from all steps. Before a step ends with more: sort the ⏳ Pending questions by "Ask to" and by topic, and merge by shape and by person (rule 3), check rule 1 again, turn the safe ones into 🟠 Assumed (rule 2), and drop the ones whose answer changes nothing (rule 7). If there are still more, say why in the summary, and suggest sending the 🔴 High ones first.
7. **Dropping or merging a question:** set it ❌ Dropped, and write in its Answer where it went ("merged into Q-12, item 4", or "the SRS answers it: §6"). Then change every place in the other files that names it to the question it went to: `check_links.py` lists the ones left (DROPPED).
8. **Questions for someone else.** When you offer questions to the user, say whom each one is for (its "Ask to"), such as "7 for you · 40 for the Owner · 5 for the CA". The user may answer any of them: they may know the answer, or may have asked. Write who answered in the Answer (`The office manager, for the Owner: (a)`). Never answer for anyone yourself.
