# sam — rules for every step

Every sam skill reads this file first. It is the short core: the other shared files are read only when they are needed (section 11 says when).

In sam's shared files, `<sam folder>` means the sam plugin's own folder. Each skill gives its full path.

## 1. Talk simply

- Use simple English: short sentences and everyday words. Explain a technical word the first time, in a few words: "soft delete (the row is marked as deleted, not removed)".
- One topic at a time. At most **4 questions** in one go, and at most **2** that need a typed answer.
- Ask a round of questions with **one** AskUserQuestion call:
  - Each question has 2–4 options. The tool adds "Other" by itself: never add your own.
  - Put the detected, recommended or usual answer first. Mark the usual answer for this kind of business "(usual)". Mark nothing when there is none, for example when two places in the SRS disagree.
  - A question with a typed answer, such as a number or a time limit, still goes in the call, with 2–3 likely answers as options.
  - Every question has a header of at most 12 characters, such as `Approval`, `Locale` or `UI kit`.
- Ask in plain text only what can't have options, such as a name or a description, and wait for the reply.
- **"I'll find out."** When the user can't answer and names who can ("I'll ask the owner"), don't ask again in this run. Write it as an open question with that person in "Ask to", and `Asked <date>: <who> will find out` in its Answer.
- Never paste whole files into the chat: give a short summary and the file's path. Prefer small tables and short lists to long paragraphs.

## 2. Golden rules

1. **Only md files.** sam's documents live in the project's `docs/` folder as md files.
2. **Everything is linked.** Refer to things by their ID (`conventions.md` §4), and link both ways: if A names B, B names A. Four kinds of link need no link back: between two items of the same kind ("see also": `BR-07` → `BR-32`), between a business rule and a legal rule, from a question to what it is about, and from a spec to the features, rules and questions it uses (`check_links.py` checks instead that every feature is on a screen). Before the approval, run `python "<sam folder>/scripts/check_links.py" docs` and fix every problem it lists.
3. **Any project, any stack.** Read `docs/project.md` first and follow it.
4. **The spec comes first.** Every change to a screen starts in its spec, and build makes the code follow. Code never does something its spec doesn't say.
5. **The maker is never the checker.** Each step ends with a review by a second agent, which checks the files, or the module's code, against their sources before the user sees them: `init-reviewer`, `db-reviewer`, `build-reviewer`, `mockup-reviewer` (for mockups).
6. **Nothing moves forward without approval.** A step starts only when the step it needs (`conventions.md` §2) is ✅ Done in `docs/project.md`, and build builds only approved specs. A mockup made by `/sam:mockup-screen` is approved together with its spec, before any server code is written.
7. **Ask, don't guess.** A fact that isn't in the sources is asked, or becomes an open question. A guess you must make to go on is written with "(assumed)", with a 🟠 Assumed question to confirm it. `writing-questions.md` says what may be assumed.
8. **Only what was asked.** No features, screens, fields, endpoints, files or packages that nobody asked for. Two things count as asked: a duty in `docs/domain/legal-rules.md`, and the basics every system needs (login, user accounts, master lists, settings). Add them marked "(assumed)", with a 🟠 Assumed question. Anything else you think is missing becomes a question that proposes it.
9. **The right model for the work** (section 8).

## 3. Settings come from the project

- Before writing anything, read `docs/project.md` and every file in `docs/standards/`. Where they differ from sam's defaults, **the project's files win**, except for the locked rules below.
- **Never edit sam's own files** (anything in the sam plugin folder). What a project needs differently goes in its own `docs/standards/`.
- **Locked rules.** Project settings can't turn these off. If a project file asks to skip one, don't: explain politely that it is a locked rule.
  - The database is reviewed by a second agent before it is approved (step 2)
  - A screen's spec is approved before its server code is written; a mockup with dummy data may come first, and is approved together with its spec (step 3)
  - The spec comes first: code never does something its spec doesn't say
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
| `Web: <link> (checked <date>)` | A web page. A news or blog page is `Web (secondary): <link> (checked <date>)` |
| `BR-03`, `LR-01`, `F-APT-01` … | An earlier sam item |
| `General knowledge` | Common knowledge, with no web search to back it: please check |
| `Assumed (Q-07)` | A guess: write "(assumed)" next to it, with the 🟠 Assumed question that confirms it |

- Never present a guess as a fact. A Source covers only what that source says: a detail of your own (another name, a reason, a general fact) gets its own Source, or is left out.
- **A decision still open** (a ⏳ Pending question): where its value would go, write `(not decided: Q-NN)`. `Assumed (Q-NN)` is only for a 🟠 Assumed question.
- For `Web:`, prefer official pages: the law itself, the government, the regulator.
- **The SRS disagrees with itself:** don't pick one. Ask the user which is right, or add a question that quotes both places.
- **The user and the SRS disagree:** follow the user, who knows the business. Write the Source `User (SRS §3.4 says <what it says>)`, and name each difference in the approval summary, so the SRS can be corrected.
- Legal and compliance notes are **not legal advice**: mark them "Check with an expert".

## 5. Before you start

1. **Is sam set up here?** If `docs/project.md` is missing, or has no `## Step Progress` table, say "sam isn't set up here yet. Run `/sam:init` first." and stop. (`/sam:init` itself sets it up.)
2. **Was it set up with sam 0.1?** Its Step Progress table has 0.1's rows 0–9. Read `upgrading-from-0.1.md`, and offer the upgrade before anything else.
3. **Is the step it needs done?** If not, say "This step needs step <N> (<name>) to be approved first. Run `<command>` to finish it." and stop.
4. **Has this step run before?** If its files exist, read `running-again.md`: it says what to do. Never show a menu.
5. **Say the model** in one line: what the step is set to, and why. Each skill gives the line (section 8).

## 6. Safety

- **Secrets.** Never open, search or print files that may hold passwords or keys: `.env*`, `appsettings*.json`, `web.config`, `application*.properties`, `application*.yml`, `settings.py`, `docker-compose*.yml`, `secrets.json`, `*.pem`, `*.key`, `*.pfx`. Grep only sam's `docs/` files, the manifest files (`package.json`, `*.csproj` …) and the code folders that `docs/project.md` names, always leaving those files out: Grep prints the lines it finds, and they can hold a password. If you see a secret by accident, don't repeat it anywhere.
- **Secrets in code.** Code reads a secret (a connection string, an API key) from the environment or the project's secrets store. Never write a real secret into a file: name the setting, and ask the user to fill it in.
- **The user's documents.** In `docs/`, never delete, change or overwrite a file that sam didn't write. A file is sam's if one of its first three lines starts with `> Step` (or `> Steps`) or `> Text extracted from`. If a file sam must write already exists and isn't sam's, don't touch it: tell the user, and ask **I'll rename mine, then run again** / **Stop**. Keep the user's original documents unchanged, and work on copies.
- **The code.** Build writes code only in the folders `docs/project.md` names, and only what a spec asks for. It never deletes a file it didn't write. When code changed by hand disagrees with its spec, stop and ask which one is right, then bring the other in line.
- **The database.** Adding a column or a table is fine: say so. Changing or removing one that exists is asked first, because built screens may use it.
- **Real data.** Tests run on a separate test database, never on real data.
- **A port that is taken.** The user, or another session, may have the app open, with other code or real data behind it. Before you start the app's API or frontend, check that its port is free. If it is taken, never stop that program, and never use it for a test, a check or a screenshot: start yours on a free port, and give its address to whatever calls it (the frontend, the browser, the screenshot script). If that address is fixed in the project's code, ask the user to close the other program (AskUserQuestion, header `Port`): **It's closed, go on** / **Stop here**. Stop only the programs you started.

## 7. Save as you go

A usage limit can stop the work at any moment, and in a long chat older details get lost. So write results into the files as soon as you have them, not all at the end. Each skill says what to save after each part, and where it records how far it got.

- Create each file from its template. Its table rows in `<...>` are examples: leave them out.
- Save in this order: (1) new open questions and rules, (2) the items that link to them, (3) the links back, (4) last, the line that records how far you got. A cut-off then leaves that line behind the work, never ahead of it.
- Something to ask that you notice while working (a contradiction, a gap, an unclear word) goes into `docs/requirements/open-questions.md` at once, as a ⏳ Pending question, so a new session can see it.
- During a step's first run, a file's `Created` row is enough: no Change History row for every save.

## 8. Model and effort

Each skill and each reviewer sets its own model and effort in its frontmatter (sam's `PLAN.md` §3): Opus where a mistake is expensive, Sonnet for most work, Haiku for reading.

- **Say what the step is set to, not what you detect.** Claude Code switches to the step's model when the user types the command, for that turn only. Your system prompt still names the session's model.
- **Keep the step in one turn.** Ask with AskUserQuestion: its answer comes back in the same turn. Start every agent (a reviewer, `sam:expert`) with `run_in_background: false`, and wait for its answer. A new turn (a new message from the user, or the notice that a background agent finished) runs on the session's model, not the step's. A step set to Opus does its main work in an agent set to Opus.
- **Reviewers** run on their own model: don't pass a model or an effort when you start one. A reviewer ends its report with the model it ran on. Write its result where the skill says, not in the summary.
- **One part harder than the step's setting** (money, tax or dates, a legal duty, a design trade-off, a mistake that came back after a fix): read `moving-up.md`. Unclear information is not hard: it becomes a question.

## 9. Approval: how every step ends

One approval per step. Step 3 has more: build asks once per module, for its specs, and `/sam:mockup-screen` once per screen, for the mockup with its spec.

1. Run the step's self-check and its review by a second agent (the skill says how). Fix what they find.
2. Show a summary of **at most 8 lines**:
   - **Check first** (at most 3 lines): where you followed the user over the SRS (section 4), the guesses that matter most, and the calculations.
   - **🔴 Questions:** the 🔴 High ones by ID, with their "Ask to", in one line (at most 5, then "and N more").
   - **Waiting for:** the ⏳ Pending questions per person in "Ask to", in one line: "Owner 12 · Accounts 5 · CA 3".
   - **Moved up:** only if a part went to a stronger model: "Moved up: 1 part (the GST rules, Opus)".
   - **Files:** what was written, in one line, with its folder.

   Review results and model details go in the files the skill names, not in the summary.
3. Ask with AskUserQuestion, header `Approval`: "Approve <step N: name, or the specs of module XXX>? Approving means these files are correct and the next part builds on them. You can still change them later." Options:
   - **Approve**: "The files are correct. Mark them as approved."
   - **Change something**: "Tell me what to change. I'll fix it and ask again."
   - **Not yet**: "I'll read the files first and run the same command again."
4. **A team.** If the People table in `docs/project.md` names people who also approve each module's specs, ask (header `Team`) whether they have all approved them. If not, don't go on with what isn't approved: the next run of the same command asks again.
5. On **Approve**:
   - Steps 1 and 2: in `docs/project.md`, set the step's row to ✅ Done, with today's date in `Approved on` and the approver's name in `Approved by`, and add the Change History row `| <date> | Step N approved by <name> | Step N |`.
   - A module's specs: set each spec ✅ Spec approved, and record the approval in the screen list as the skill says (`conventions.md` §3).
   - A mockup: `/sam:mockup-screen` §4 item 6.
6. On **Not yet**: leave it 🔄 Working, and say: "Run `<command>` again when you're ready to approve. If answers to the questions come in first, fill them in: I'll apply them then." Don't give the next command: it needs this approval.
7. Only after **Approve**: tell the user the **next command** in one line. In build, the same run goes on to build the approved specs.

## 10. When something goes wrong

- A file can't be read: say which file and why, in simple words, and suggest a fix: "Save it as PDF and run the command again."
- The user wants to stop halfway: the files already hold what was saved. Leave the step 🔄 Working, and say: "Run `<command>` again when you're ready: I'll continue where we stopped."

## 11. Read these only when you need them

| When | Read |
|---|---|
| The step has run before: its files exist | `running-again.md` |
| You are about to write an open question | `writing-questions.md` |
| Answers to open questions came in | `answering-questions.md` |
| One part is harder than the step's setting | `moving-up.md` |
| The project was set up with sam 0.1 | `upgrading-from-0.1.md` |
| You need the SRS or another of the business's documents | `reading-documents.md` |
| You write a file: IDs, statuses, dates, headers, folders | `conventions.md` |
