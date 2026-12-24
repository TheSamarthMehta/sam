# sam — conventions

The formats every sam skill uses, so that each step can read what the others write. These formats are locked: projects can't change them.

## 1. The docs folder

Each step creates its own files when it runs. No empty folders are created up front.

| Path | Written by |
|---|---|
| `docs/project.md` | Step 1 `/sam:init`; every step updates its row in Step Progress |
| `docs/standards/` | Step 1, from sam's defaults; the first `/sam:build` fills in where common code goes, in `code-rules.md`, and the brand, in `design-system.md` (the first `/sam:mockup-screen` does it for the frontend, if it comes first) |
| `docs/domain/` | Step 1 |
| `docs/requirements/srs/` | The SRS, with sam's text copies (`*.extracted.md`, and `*.extracted/` and `*.media/` folders), and the business's papers in `samples/`: the user or step 1 |
| `docs/requirements/open-questions.md` | Every step adds its questions |
| `docs/requirements/` (the other files) | Step 1 |
| `docs/roles.md`, `docs/workflows/` | Step 1 |
| `docs/screens/_index.md` | Step 1 writes the screen list; step 3 keeps each screen's status and each module's approval |
| `docs/screens/<screen folder>/` | Step 3: the screen's `spec.md`, and its screenshots in `desktop/` and `mobile/` |
| `docs/database/` | Step 2 `/sam:db`; step 3 adds a column or a table that a screen needs |
| `docs/api/shared.md` | Step 3: the endpoints that two or more screens use |
| The project's code | Step 3, in the folders that `docs/project.md` names |

## 2. The steps

Use these exact numbers, names and commands everywhere.

| # | Step | Command | Needs |
|---|---|---|---|
| 1 | Setup and understanding | `/sam:init` | — |
| 2 | Database | `/sam:db` | Step 1 |
| 3 | Build | `/sam:build` | Step 2, and each module's specs approved before they are built |

- Every step checks its own work with a reviewer agent before the approval, so there are no separate checking steps.
- Step 3 runs **module by module**: login and roles, then master lists, then the main modules, then reports and dashboards. Its row is 🔄 Working from the first `/sam:build` or `/sam:mockup-screen`, and ✅ Done when every screen in the screen list is 🎉 Done (⏸️ Later screens don't count).
- `/sam:mockup-screen` is part of step 3 and has no row of its own: for the screens the user picks, it builds a mockup with dummy data first, and connects it after approval.
- **Tool:** `/sam:status` shows progress. It isn't a step, has no row in the Step Progress table, runs any time and only reads.

## 3. Progress and approvals

**Step status**, in the Step Progress table of `docs/project.md`:

| Status | Meaning |
|---|---|
| ⏳ Waiting | Not started |
| 🔄 Working | Started, not approved yet |
| ✅ Done | Approved (step 3: every screen 🎉 Done) |

The table has exactly these columns and rows:

```markdown
| # | Step | Command | Status | Approved on | Approved by |
|---|------|---------|--------|-------------|-------------|
| 1 | Setup and understanding | `/sam:init` | ✅ Done | 10-Dec-2026 | Asha |
| 2 | Database | `/sam:db` | 🔄 Working | — | — |
| 3 | Build | `/sam:build` | ⏳ Waiting | — | — |
```

**Module approvals** (step 3) are kept in `docs/screens/_index.md`, in a `## Module Approvals` table with one row per module, added when every screen of the module has an approved spec (⏸️ Later screens don't count):

```markdown
| Module | Specs approved on | Approved by | Done on |
|--------|-------------------|-------------|---------|
| USR    | 21-Dec-2026       | Asha        | —       |
```

"Approved by" names everyone who approved (the approver, and the team if `docs/project.md` names one). "Done on" is filled in when every screen of the module is 🎉 Done.

## 4. IDs

IDs never change and are never reused. Numbers have at least 2 digits (`01`, `02`, … `99`, `100`). A new item takes the next number after the highest one in use.

| Thing | Format | Example | Defined in |
|---|---|---|---|
| Business rule | `BR-<NN>` | `BR-07` | `docs/domain/business-rules.md` |
| Legal rule | `LR-<NN>` | `LR-02` | `docs/domain/legal-rules.md` |
| Module | 3 capital letters | `APT` | `docs/requirements/modules.md` |
| Feature | `F-<MODULE>-<NN>` | `F-APT-03` | `docs/requirements/modules.md` |
| Non-functional requirement | `NFR-<NN>` | `NFR-04` | `docs/requirements/non-functional.md` |
| Open question | `Q-<NN>` | `Q-12` | `docs/requirements/open-questions.md` |
| Role | Title Case, singular; the name is its ID | `Receptionist` | `docs/roles.md` |
| Workflow | One file per entity that moves through stages, named after the entity in lower case with hyphens | `FeePayment` → `fee-payment.md` | `docs/workflows/` |
| Stage | The words the sources use, in Title Case | `Booked`, `Partly Paid` | the entity's workflow file |
| Screen | `SCR-<MODULE>-<NN>` | `SCR-APT-01` | its row in `docs/screens/_index.md`, and its spec |
| Table | Its name, from `naming-rules.md` | `appointments` | `docs/database/tables/<table>.md` |
| Endpoint | `METHOD /path` | `POST /api/appointments` | the spec of the screen that uses it (section 10), or `docs/api/shared.md` |
| Test | `T<N>`, numbered inside each spec | `T1` | the spec's section 12 |
| Bug | A number inside each spec; elsewhere `<screen> bug <N>` | `SCR-APT-01 bug 2` | the spec's section 15 |

- **A screen's folder** is its ID and its name, in lower case with hyphens: `docs/screens/SCR-APT-01-book-appointment/`. It holds `spec.md`, and its screenshots in `desktop/` and `mobile/` with the same file names in both: `normal.png`, `empty.png`, `error.png`, `slot-taken.png` (a dark-theme copy adds `-dark`: `normal-dark.png`). Screenshots are always taken for showcase screens; other screens have the folders only when they have screenshots.
- Entities are named in singular PascalCase, such as `Appointment`; the name is their ID. Use the full words, not a short form: `GoodsReceiptNote`, not `GRN` (the glossary explains GRN).
- When the SRS numbers its own requirements (`FR-07`, `ADM-03`), don't try to make sam's numbers match: number the features in order, and keep the SRS's number in the Source (`SRS ADM-03`).
- `System` in a "Used by" column means the system does it by itself; it isn't a role.
- Common module codes for the basics: `USR` (Users & login), `MST` (Masters), `SET` (Settings).
- Open questions always use the columns of `shared/templates/open-questions.md`, in one table per section (`## General`, then one section per module). Rows stay in ID order: a new question goes at the end of its section. When step 1 writes the modules, it moves each earlier question that belongs to one module from General into that module's section, with the same ID, in ID order.

## 5. Other statuses and labels

| Used for | Values |
|---|---|
| Screens | 📋 Listed → 📝 Spec written → 🎨 Mockup ready → ✅ Spec approved → 🔨 Building → 🎉 Done. 🎨 Mockup ready: the mockup from `/sam:mockup-screen` is built and waits for the user's approval; it follows 📝 Spec written (or ✅ Spec approved or 🔨 Building, when an approved spec gets a mockup or an approved mockup changes before it is connected), and its approval sets ✅ Spec approved. ✏️ Spec changed: built, then its spec was edited, and the next build updates it. ⏸️ Later: not in this version; it follows the status, with its reason: `📝 Spec written · ⏸️ Later (Q-58)` |
| Design levels | `basic` · `standard` (the default) · `showcase`. `docs/standards/design-system.md` says what each one gets |
| Browser test (a spec's Basic Info) | `Yes (<why>)`, for login, money (fees, payments) or the main flow · `No` |
| Requirements Covered (a spec's section 3) | ⏳ Not met yet · ✅ Met, and its tests pass |
| Tests (a spec's section 12) | `- [ ] T1 API: <what> → <result>`, ticked `[x]` when it passes. Kinds: API · Permission · Browser |
| Screen kinds | List · Form · Details · Dashboard · Report · Wizard · Other |
| Devices | Desktop · Mobile · Both |
| Who can open a screen | Role names · `Anyone` (before login) · `Every role` (every logged-in user) |
| Who can call an endpoint | Role names, with what they may reach where it matters (`Student (own tasks)`) · `**Public**: no login needed` |
| Open questions | ⏳ Pending · 🟠 Assumed · ✅ Answered · ❌ Dropped. While a question is ⏳ Pending, its Answer is `—` if nobody has been asked yet, or `Asked <date>: <who> will find out` |
| Question priority | 🔴 High (a screen or the database can't be designed without the answer, or a wrong guess has legal or money risk) · 🟡 Medium (changes details) · 🟢 Low (can wait) |
| Applied answers | An Answer that sam has put into the documents ends with "→ applied to <IDs> on <date>" |
| Feature priority | Must · Should · Could |
| Permissions (`docs/roles.md`) | ✅ may do it · — may not · ? not decided (its question is in the row's Source) |
| Who sees what (`docs/roles.md`) | All · Own <what> (`Own batches`, `Own child`) · — none · ? not decided |
| Legal rules | ⏳ To check · ✅ Confirmed · ❌ Not applicable |
| Removed items | `❌ Removed: <reason>` in the row's Source column; the other cells struck through (`~~F-APT-03~~`) |
| Bug priority | 🔴 High · 🟡 Medium · 🟢 Low |
| Bug status | 🐞 Open · 🔧 Fixed (to test again) · ✅ Closed. Open = not ✅ Closed |

**What counts as an approved mockup**, for `/sam:mockup-screen` and `/sam:build`:

- The spec is ✅ Spec approved, 🔨 Building or 🎉 Done, and it has a mockup: a row in the approval table of its `### Mockup` part, or a mockup from sam 0.1 (approved in 0.1 or not).
- An ⏳ Open round, or a spec change the mockup doesn't have yet, takes the approval back, until the screen is 🎉 Done for the first time: the mockup gets the change as a round (`/sam:mockup-screen` §4), and the user looks again. A spec change is a row in the spec's Change History that changes what the screen shows, does or sends, below its last `Mockup …` row (or below its row with the Reason `Move to sam 0.2`, if that one comes later). When an endpoint in `docs/api/shared.md` changes, each spec whose screen shows or sends what changed gets such a row too, naming the endpoint.
- A 🎨 Mockup ready screen with a row in its approval table was approved just before its run stopped. If nothing took that approval back since, finish `/sam:mockup-screen` §4 item 6, without asking again or writing a row twice: then it counts.
- While the spec is 📝 Spec written or 🎨 Mockup ready, an approval or review from sam 0.1 doesn't count: the user looks again.
- An approved mockup is "not connected yet" until its screen is 🎉 Done for the first time. Just before that, the spec's Change History gets the row `Mockup connected`, so that this can be told whatever the status is later. From then on the mockup is history: when the spec changes (✏️ Spec changed), `/sam:build` changes the screen like any other built one. At ✅ and 🔨 only this row counts. A 🎉 Done or ✏️ Spec changed screen whose mockup has no such row was connected before sam wrote it: add the row before you change its status.
- Parts headed "(sam 0.1)" aren't the `### Mockup` part, and stay as history. What is written about that mockup from now on (a review, a round, an approval, the real check) goes in a new `### Mockup` part from the template.

## 6. Dates

Write dates as `DD-Mon-YYYY`, for example `10-Dec-2026`. Use today's date.

## 7. Every file sam writes

- Starts with a `# Title`, then a line `> Step <N> · Last updated: <date>`, plus the main source where it helps. A file that several steps write names them all: `docs/project.md` and `open-questions.md` start with `> Steps 1–3`, and `docs/screens/_index.md` with `> Steps 1 and 3`.
- This line is how sam knows a file is its own (`rules.md` §6). Update its `Last updated` date whenever you change the file. A file that sam 0.1 wrote may still name a 0.1 step: `upgrading-from-0.1.md` §4.
- Ends with a Change History table. A file gets a `Created` row when it is made; after that, each run that changes it adds one row, not one per save. (In a screen's spec, a mockup, each of its rounds, its approval and its connection add a row each: section 5.) Setting a step to 🔄 Working needs no row; an approval does. The Reason is the step (`Step 2`), a question (`Q-07`), or the person who asked for the change (`Asha`):

```markdown
## Change History
| Date | Change | Reason |
|------|--------|--------|
| 10-Dec-2026 | Created | Step 1 |
```

- Every item has a Source (`rules.md` §4).
- **Two exceptions:** the SRS text copies (`*.extracted.md`, and the files in `*.extracted/` folders) start with the line in `reading-documents.md` §2 and have no title or Change History; and the project's code follows the project's own style, with no sam header: each spec's Build Record lists the files build wrote for it.

## 8. A screen spec

`docs/screens/<screen folder>/spec.md`: the one place that says what a screen must do, how, how it is tested and how polished it must be. Its sections, in this order, with these numbers:

| # | Section | What it holds |
|---|---|---|
| 1 | Basic Info | A table: Module · Kind · Features · Records · Who can open · Device · Design level · Browser test · Status · Source |
| 2 | Purpose | One or two lines |
| 3 | Requirements Covered | Each feature, rule and NFR the screen meets: Requirement · Met by · Tested by · Status |
| 4 | Fields | Field · Type · Required · Validation · Source · DB Column |
| 5 | Buttons | Button · Who sees it · What happens · Feature · Rules |
| 6 | Role Differences | What each role sees or may do differently |
| 7 | Business Rules | The rules this screen checks |
| 8 | Messages | When · Message |
| 9 | Navigation | Comes from · Goes to |
| 10 | Endpoints | The shared ones it uses, linked to `docs/api/shared.md`, then its own |
| 11 | Layout | Showcase screens only: a sketch, approved with the specs |
| 12 | Tests | `T1`, `T2` …, written when the screen is built |
| 13 | Open Questions | Links to its questions in `docs/requirements/open-questions.md` |
| 14 | Build Record | Built on · From spec version · Files · Tests · Screenshots · Review. An optional `### Mockup` part, for a screen made with `/sam:mockup-screen`: how to open it, the code folder, the states and their screenshots, the review, the rounds of feedback, the approval, the real check and the normal build check |
| 15 | Bugs | # · Bug · Found by · Priority · Status |
| — | Change History | As in section 7 |

- The numbers never change: a spec without a layout goes from section 10 to section 12. A section with nothing in it yet says so in one line.
- **An endpoint**, in a spec or in `docs/api/shared.md`, is a `### METHOD /path — Name` block (`## …` in `shared.md`): a table of Who can call · Feature (`Used by screens` in `shared.md`) · Tables used, and any other rows it needs; then `Request:` and `Success (<code>):`, each with a JSON example; then a table `| Error | When | Message |`; then the lines `- Rules checked:` and `- After success:`.
- **Things that aren't screens** (messages, automatic jobs, documents such as receipts) get a short spec of their own in `docs/screens/not-screens/<MODULE>-<name>.md`, with only the sections that apply, and are built with their module.
- A filled-in example of each format: sam's `PLAN.md` §7 (the spec §7.2, a table §7.3, shared endpoints §7.4).

## 9. Reading documents

How to find and read an SRS (PDF, Word, md or images): `reading-documents.md`.
