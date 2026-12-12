# sam — conventions

The formats every sam skill uses, so that each skill can read what the others write. These formats are locked: projects can't change them.

## 1. The docs folder

Each step creates its own files when it runs. No empty folders are created up front.

| Path | Written by |
|---|---|
| `docs/project.md` | Step 0 `/sam:init`; every step updates its row in Step Progress |
| `docs/standards/` | Step 0 `/sam:init` |
| `docs/domain/` | Step 1 `/sam:learn-domain` |
| `docs/requirements/srs/` | The SRS, with sam's text copies (`*.extracted.md`, and `*.extracted/` and `*.media/` folders), and the business's papers in `samples/`: the user, step 1 or step 2 |
| `docs/requirements/open-questions.md` | Steps 1–9 and change requests: every step adds its questions |
| `docs/requirements/` (the other files) | Step 2 `/sam:read-srs` |
| `docs/roles.md` | Step 3 `/sam:map-users` |
| `docs/workflows/` | Step 3 `/sam:map-users` |
| `docs/screens/` | Step 4 `/sam:list-screens`, then steps 5–8 |
| `docs/database/` | Step 5 `/sam:design-db` |
| `docs/api/` | Step 6 `/sam:define-apis` |
| `docs/releases/` | Step 9 `/sam:deploy` |
| `docs/change-requests/` | `/sam:change-request` (a tool, not a step) |

## 2. The steps

Use these exact numbers, names and commands everywhere.

| # | Step | Command | Needs step |
|---|---|---|---|
| 0 | Setup | `/sam:init` | — |
| 1 | Domain knowledge | `/sam:learn-domain` | 0 |
| 2 | Requirements | `/sam:read-srs` | 1 |
| 3 | Users & workflows | `/sam:map-users` | 2 |
| 4 | Screen list | `/sam:list-screens` | 3 |
| 5 | Database design | `/sam:design-db` | 4 |
| 6 | API list | `/sam:define-apis` | 5 |
| 7 | Mockups & approval | `/sam:build-mockup`, then `/sam:review-screen` | 6 |
| 8 | Build & test | `/sam:build-screen` | 7, per screen |
| 9 | Deployment | `/sam:deploy` | 8 |

- Every step that writes documents or code (steps 1–8) checks its own work with a reviewer agent before the approval, so there are no separate checking steps.
- Steps 7 and 8 run **screen by screen**. A screen can enter step 8 as soon as it is ✅ Approved. Their row in the Step Progress table is 🔄 Working while any screen is in that step, and ✅ Done when every screen has passed it: step 7 when every screen is ✅ Approved, step 8 when every screen is 🎉 Done. The screen files hold the details.

**Tools.** Two commands are not steps and have no row in the Step Progress table:

| Tool | Command | When |
|---|---|---|
| Progress | `/sam:status` | Any time. It only reads |
| Change requests | `/sam:change-request` | After step 2 is ✅ Done, whenever something already approved has to change. Tracked in `docs/change-requests/_index.md` |

## 3. Step status (the Step Progress table in `docs/project.md`)

| Status | Meaning |
|---|---|
| ⏳ Waiting | Not started |
| 🔄 Working | Started, not approved yet |
| ✅ Done | Approved |

The table has exactly these columns:

```markdown
| # | Step | Command | Status | Approved on | Approved by |
|---|------|---------|--------|-------------|-------------|
| 0 | Setup | `/sam:init` | ✅ Done | 10-Dec-2026 | Asha |
| 1 | Domain knowledge | `/sam:learn-domain` | 🔄 Working | — | — |
```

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
| Screen | `SCR-<MODULE>-<NN>` | `SCR-APT-01` | its own file in `docs/screens/`, named after its ID and name: `SCR-APT-01-book-appointment.md` |
| Change request | `CR-<NNN>` | `CR-001` | `docs/change-requests/` |

- Entities are named in singular PascalCase, such as `Appointment`; the name is their ID. Use the full words, not a short form: `GoodsReceiptNote`, not `GRN` (the glossary explains GRN).
- When the SRS numbers its own requirements (`FR-07`, `ADM-03`), don't try to make sam's numbers match: number the features in order, and keep the SRS's number in the Source (`SRS ADM-03`).
- Tables use their name; APIs use `METHOD /path`, such as `POST /api/appointments`.
- `System` in a "Used by" column means the system does it by itself; it isn't a role.
- Common module codes for the basics: `USR` (Users & login), `MST` (Masters), `SET` (Settings).
- Open questions always use the columns of `shared/templates/open-questions.md`, in one table per section (`## General`, then one section per module). Rows stay in ID order: a new question goes at the end of its section. When step 2 creates the module sections, it moves each earlier question that belongs to one module from General into that module's section, with the same ID, in ID order.

## 5. Other statuses and labels

| Used for | Values |
|---|---|
| Open questions | ⏳ Pending · 🟠 Assumed · ✅ Answered · ❌ Dropped. While a question is ⏳ Pending, its Answer is `—` if nobody has been asked yet, or `Asked <date>: <who> will find out` |
| Question priority | 🔴 High (the screen or database can't be designed without the answer, or a wrong guess has legal or money risk) · 🟡 Medium (changes details) · 🟢 Low (can wait) |
| Applied answers | An Answer that sam has put into the documents ends with "→ applied to <IDs> on <date>" |
| Feature priority | Must · Should · Could |
| Permissions (`docs/roles.md`) | ✅ may do it · — may not · ? not decided (its question is in the row's Source) |
| Who sees what (`docs/roles.md`) | All · Own <what> (`Own batches`, `Own child`) · — none · ? not decided |
| Legal rules | ⏳ To check · ✅ Confirmed · ❌ Not applicable |
| Removed items | `❌ Removed: <reason>` in the row's Source column; the other cells struck through (`~~F-APT-03~~`) |
| Screens | 📝 Draft → 🗄️ DB Mapped → 🔌 APIs Defined → 🟡 Mockup Ready → ✅ Approved → 🔨 In Dev → 🧪 Testing → 🎉 Done |
| Screen kinds | List · Form · Details · Dashboard · Report · Wizard · Other |
| Who can open a screen | Role names · `Anyone` (before login) · `Every role` (every logged-in user) |
| Bug priority | 🔴 High · 🟡 Medium · 🟢 Low |
| Bug status | 🐞 Open · 🔧 Fixed (to test again) · ✅ Closed. Open = not ✅ Closed |
| Change request status | ⏳ Waiting for decision · ✅ Approved · 🔨 In progress · 🎉 Done · ⏸️ Later · ❌ Rejected. Open = ⏳, ✅ or 🔨 |
| Change request priority and size | 🔴 High · 🟡 Medium · 🟢 Low |

## 6. Dates

Write dates as `DD-Mon-YYYY`, for example `10-Dec-2026`. Use today's date.

## 7. Every file sam writes

- Starts with a `# Title`, then a line `> Step <N> · Last updated: <date>`, plus the main source where it helps. A file that several steps write names them all, for example `> Steps 1–9 · Last updated: <date>`. A file that only the change-request tool writes starts with `> Change request · Last updated: <date>`.
- This line is how sam knows a file is its own (`rules.md` §5). Update its `Last updated` date whenever you change the file. `docs/project.md` starts with `> Steps 0–9`, because every step updates its Step Progress row.
- Ends with a Change History table. A file gets a `Created` row when it is made; after that, each run that changes it adds one row (not one per save). Setting a step to 🔄 Working needs no row; an approval does. The Reason is the step (`Step 2`), a question (`Q-07`) or a change request (`CR-001`):

```markdown
## Change History
| Date | Change | Reason |
|------|--------|--------|
| 10-Dec-2026 | Created | Step 1 |
```

- Every item has a Source (`rules.md` §4).
- **The one exception:** the SRS text copies (`*.extracted.md`, and the files in `*.extracted/` folders). They start with the line in `reading-documents.md` §2 and have no title or Change History.

## 8. Reading documents

How to find and read an SRS (PDF, Word, md or images): `reading-documents.md`.
