# sam — Spec → Approve → Make

> The master plan for the **sam** skills. Every decision we agreed on is written here.
> Last updated: 24-Dec-2026 · Version 0.2.0-alpha.4: the rules and formats of the 3 steps are written, and `/sam:build` is in, with `/sam:mockup-screen` for mockups first; `/sam:init` and `/sam:db` are not built yet (the plugin keeps 0.1.0's `init` and `status`; its step commands 1–4 are removed)

---

## 1. What sam is

sam is a set of Claude Code skills that takes **any** software project from its SRS to working, tested screens, in three commands:

| # | Command | What it does | You approve |
|---|---|---|---|
| 1 | `/sam:init` | Sets up the project, reads the SRS, and writes the domain, requirements, roles and the list of screens | Once |
| 2 | `/sam:db` | Designs the database | Once |
| 3 | `/sam:build` | Writes one spec per screen, then builds its endpoints, the screen and its tests, one module at a time | Once per module |
| Any time in step 3 | `/sam:mockup-screen` | For the screens you pick: a mockup with dummy data first, approved by looking, then connected | Once per screen |
| Any time | `/sam:status` | Shows where you are, and the next command | — |

A developer installs sam from GitHub, opens their project and types the next command. sam finds out what it can by itself and asks only what it can't.

It works for any stack. Each project describes its own stack in `docs/project.md`, and the skills follow it. The exact formats (IDs, statuses, file headers) are in `shared/conventions.md`, and the rules every skill follows are in `shared/rules.md`. If this plan and those files ever disagree, those files win.

### Why 3 steps (decided 20-Dec-2026)

Version 0.1 had 10 steps and 13 commands. It was thorough but slow: every step read about 70 KB of rules before starting, started a reviewer that re-read everything from scratch, ran at high effort, and stopped for approval several times. Developers who install sam want to type a command and get on.

| Approach | Commands | Trade-off |
|---|---|---|
| 10 steps (0.1) | 13 | Thorough, but slow, with many stops and a lot to learn first |
| 6 steps | init, screens, db, api, build, deploy | Keeps the screens before the database, but 6 commands is still too long |
| **3 steps (picked)** | **init, db, build** | Fewest commands. The database now comes before the full screen specs, so init writes a screen list with each screen's key fields, and the database is checked against it. Endpoints are written per screen in build, so the ones several screens use go in one shared file |

### Goals

- Three commands take a project from its SRS to working, tested screens.
- One approval per step, and one per module in build (per screen for a mockup).
- **One spec per screen**, the single place that says what the screen must do, how, how it is tested and how good it must look. Changing a screen means changing its spec; build makes the code follow.
- Fast tests.

**Not now:** a separate API step, deployment, the change-request tool. Their 0.1 design is in git history (commit `31fc7e2`); section 10 says when they might come back.

**Must never happen:** a step that stops to ask again and again · specs and code drifting apart · a rebuild that wipes fixes · browser tests on every screen · showcase effort spent on every screen · summaries too long to read.

---

## 2. Golden rules

1. **Only md files.** No Jira. Everything is tracked in md files inside the project's `docs/` folder.
2. **Everything is linked.** Every item has an ID, and files refer to each other by ID, in both directions: feature ↔ rule ↔ question ↔ screen ↔ table ↔ endpoint ↔ test.
3. **Any project, any stack.** Every skill reads `docs/project.md` first and adapts (SQL Server or MongoDB, .NET or Express, …).
4. **The spec comes first.** Every change to a screen starts in its spec, and build makes the code follow. Code never does something its spec doesn't say.
5. **The maker is never the checker.** A reviewer agent checks init's files, the database, each run's mockups, and each module's code.
6. **Nothing moves forward without approval.** Init, the database, and each module's specs are approved before the next part starts. A mockup is approved together with its spec, before any server code is written.
7. **Ask, don't guess.** When something is unclear, sam asks you or writes it down as an open question. A guess is always marked "(assumed)", with a question to confirm it.
8. **Only what was asked.** No extra features, screens, fields, endpoints or packages.
9. **The right model for the work** (section 3).

---

## 3. Speed, models and effort

### Speed rules, for every step

- **Read little.** `shared/rules.md` is the core that every step reads: about 14 KB, half of 0.1's (the first aim, about 5 KB, would have dropped rules that 0.1's tests taught). Running a step again, writing questions, applying answers to them, moving a part up to a stronger model and upgrading from 0.1 each have their own file, read only when needed.
- **One reviewer per step** (per module in build, per run for mockups), never one per part. It reads only what it checks.
- **One approval** per step (per module in build, per screen for a mockup), with AskUserQuestion: **Approve** / **Change something** / **Not yet**.
- **Short summaries:** at most 8 lines: what to check first, the 🔴 questions, the files written, the next command. Review results and model details go in the files, not the summary.
- **No menu when a step runs again.** sam reads the state: work not finished → it continues; answers to questions filled in → it applies them; step done → it asks what to change.
- **Save as you go.** Every step saves after each part, so a run that stops (limits, a closed window) continues where it stopped when the command is typed again.

### Models and effort

Each command runs on the model and effort its work needs, set in its frontmatter:

| Command | Model · effort | Its reviewer | Why |
|---|---|---|---|
| `/sam:init` | Sonnet · high | **Opus** · high, once | Everything else builds on the requirements |
| `/sam:db` | **Opus** · high | **Opus** · high | The costliest thing to get wrong |
| `/sam:build` | Sonnet · high | **Opus** · high, once per module | Code from a clear spec; the check covers security, permissions and rules |
| `/sam:mockup-screen` | Sonnet · high | `mockup-reviewer`: Sonnet · high. Connecting: `build-reviewer`, **Opus** · high, once per run | A screen from a clear spec; connecting is checked like build |
| `/sam:status` | Haiku · low | — | Only reads |

What 0.1's tests taught, which still holds (tested 11-Dec-2026):

- Claude Code switches to the command's model when you type the command, for that turn only. So a step set to Opus does its main work in an agent set to Opus.
- Every agent starts in the foreground (`run_in_background: false`), and every question uses AskUserQuestion, so the step stays in one turn and on its model. In a test, a reviewer left in the background moved the rest of the step onto the user's own model, Opus, and cost more than the whole Sonnet part.
- The model can't see the switch, so sam tells you what each step is **set to**.
- When one part is harder than usual (money, tax or dates, a legal duty, a design trade-off, a mistake that came back after a fix), sam hands just that part to the `expert` agent on a stronger model, at most twice per run without asking, and says so in one line. Unclear information is not hard: it becomes a question for the client.

---

## 4. Each step

### 4.1 Step 1: Setup and understanding — `/sam:init`

Replaces 0.1's steps 0–4 (`init`, `learn-domain`, `read-srs`, `map-users`, `list-screens`) and keeps what their tests taught. One run, in this order:

1. **Setup.** Looks only at manifest files (`package.json`, `*.csproj` …) to find the stack. Never opens `.env`, `appsettings*.json` or other files that may hold passwords. Asks only what it couldn't find: the project's name and purpose, the stack, the UI kit, the locale, and the approver's name. It also asks whether they build alone or with a team. **Alone:** they approve everything. **With a team:** it asks who else must approve each module's specs (a teammate or the client); init and the database are still approved by the approver alone (decided 20-Dec-2026). Writes `docs/project.md` and copies the default standards into `docs/standards/`, where the project can change them.
2. **Read the SRS** (PDF, Word or md, with the scripts in `scripts/`). No SRS → asks about the project instead, one topic at a time.
3. **Domain:** an overview, a glossary, the main things (entities, with personal data marked), business rules with worked examples for calculations, and legal rules (in India the DPDP Act; GST only where it applies).
4. **Requirements:** modules with 3-letter codes, numbered features linked to their rules, non-functional requirements with numbers, and a coverage check that nothing in the SRS was missed.
5. **Users:** roles, user counts, who sees which records, the permissions table (role × feature), and the workflows (stages, moves and a diagram) of everything that moves through stages.
6. **Screen list** (`docs/screens/_index.md`): every screen with its module, kind, who can open it, its features, its **key fields** and a suggested **design level** (section 4.3); the things that aren't screens; each role's menu. It still reminds you of the screens people forget (login, forgot and change password, user accounts, master lists, settings, a home screen for each role). There are no screen files yet: build writes the specs.
7. **Open questions** for the client, in one file, within the limits of `shared/writing-questions.md`: only what the sources don't answer, money, tax and approval decisions never assumed, and one question with numbered items instead of many of the same shape.

Then one reviewer checks it all against the SRS, `scripts/check_links.py` checks the links, and you approve once.

### 4.2 Step 2: Database — `/sam:db`

- One md file per table (or per collection, for MongoDB), and a relationship diagram in `_index.md`
- Standard columns in every table: `id`, `created_at`, `created_by`, `updated_at`, `updated_by`, `is_deleted`, `is_active`
- Business rules enforced in the database (unique keys, …), master tables instead of hard-coded values, names from `docs/standards/naming-rules.md`
- The script: `schema.sql` (SQL databases) or models (MongoDB)

Before you see it, the **db reviewer** runs 6 checks:

1. **Screen check:** every key field in the screen list has a column
2. **Requirement check:** every requirement is covered by a table
3. **Workflow check:** every stage can be stored
4. **Roles check:** roles and permissions can be stored
5. **Future check:** "what if" questions (a 2nd branch, a tax change, 10 lakh rows, …)
6. **Quality check:** money and text types as `docs/standards/db-rules.md` says, standard columns, naming rules, indexes

❌ **Must fix** → sam fixes the design and the reviewer checks again, until everything passes · ⚠️ **Client decision** → a new `Q-` question in `docs/requirements/open-questions.md`. Then you approve once.

### 4.3 Step 3: Build — `/sam:build`

#### How to use it

| You type | sam does |
|---|---|
| `/sam:build` | The next module that isn't done |
| `/sam:build APT` | That module |
| `/sam:build SCR-APT-01` | That screen. Already built and its spec changed since? It changes only what the change touches |
| `/sam:build SCR-APT-01 showcase` | Sets the screen's design level in its spec first, then builds it. After a module code (`/sam:build APT basic`), it sets every screen in the module |

Modules are built in this order: login and roles → master lists → the main modules → reports and dashboards.

#### What one run does

1. **Specs.** Writes a spec for every screen of the module that doesn't have one yet, as `spec.md` in the screen's own folder (template 7.2), from the requirements, roles, workflows, screen list and database. An endpoint only this screen uses is written in its own spec; one that two or more screens use goes in `docs/api/shared.md`, and the specs link to it. A showcase screen's spec also gets a layout sketch. Things that aren't screens (messages, automatic jobs, documents such as receipts) get a short spec of their own, with only the sections that apply, and are built with their module.
2. **One approval** for the module's specs. After **Approve**, the same run goes on to build them. Only approved specs are built. If `project.md` names other approvers (a team), sam also asks whether they have all approved (they read the spec files). If not, it stops, and `/sam:build` continues once they have. Who approved, and when, is written in the screen list.
3. **Common code** (first run only). sam asks once where common code goes (UI components, API calls, helpers, constants) and for the brand and layout, writes the answers into `docs/standards/code-rules.md` and `design-system.md`, and builds the common pieces first. No code is copied between screens, and no fixed values (statuses, messages, limits) are typed inside a screen.
4. **Each screen**, in this order:
   - **Database:** a missing column or table → sam adds it with the stack's migration, updates the table's md file and tells you. Changing or removing an existing column → it asks first, because built screens may use it.
   - **Endpoints**, with their permissions and the rules they check
   - **The screen**, at its design level, in the project's frontend with its own UI kit
   - **Its tests**
5. **Tests, fast by default:**
   - For every endpoint: API tests (success, and each error) and permission tests (each role allowed or refused). They run after each screen, together with all earlier tests.
   - Browser tests only for login, money (fees, payments) and screens whose spec says `Browser test: Yes`. They run once, at the end of the module.
   - A separate test database, never real data.
6. **Review.** At the end of the module, the **build reviewer** checks the module's code against its specs: endpoints, permissions, validations, naming, basic security, copied code, fixed values inside screens, and common code that wasn't used. ❌ Must-fix problems are fixed before the module is done.
7. **Done.** A screen is 🎉 Done when its tests pass and it has no open 🔴 bug. Its spec's **Build Record** lists the files and the spec version it was built from. Then a short summary and the next command.

A module too big for one run is saved after each screen; typing `/sam:build` again continues it.

#### Changing a screen later

- **A change** (we want something different): edit the spec, or tell sam what to change and it edits the spec. Then run `/sam:build SCR-…`. sam compares the spec with its Build Record and changes only what the change touches. It never wipes the screen and starts again.
- **A bug** (it doesn't do what the spec says): it goes in the spec's Bugs table; sam fixes it and runs the tests again.
- **Code changed by hand** that now disagrees with its spec: build stops and asks which one is right, then brings the other in line.

#### Design levels

Every screen has a design level, shown in the screen list and in its spec's Basic Info. Init suggests one for each screen; you can change it there, in the spec, or on the command.

| Level | Use it for | What build does |
|---|---|---|
| `basic` | Screens staff use now and then: master lists, settings, simple forms | The UI kit's components as they come, and the design system. Normal, empty and error states. Works on desktop and mobile. Fastest |
| `standard` (default) | Most screens | Everything in basic, plus loading and validation states, each role's view, spacing and type from `design-system.md`, and clear messages |
| `showcase` | Screens that sell the app or get the most use: login, each role's home, the main flow (booking, paying), or any screen you choose | Everything in standard, plus a layout sketch in the spec (approved with the specs), polished details (a clear visual order, icons, pictures for empty states, small transitions), and screenshots on desktop and mobile (in the screen's `desktop/` and `mobile/` folders), checked against the spec and the design system and fixed, up to 2 rounds. Slowest, and uses more of your limits |

- Every level uses the same UI kit and design system, so the app still looks like one app. A level changes the polish, never what the screen does.
- Changing the level of a built screen reworks only its look: its data, endpoints and tests stay.

#### Mockups first, for the screens you pick

For a screen the client must see first (a dashboard, the main flow), `/sam:mockup-screen SCR-APT-01` (one or more screen IDs) shows the real screen before any server work. The design: `docs/superpowers/specs/2026-12-23-mockup-screen-design.md`. The steps: `skills/mockup-screen/SKILL.md`.

1. **Mockup.** sam writes the spec if there is none, then builds the real screen at its design level, on dummy data, with screenshots on desktop and mobile. Nothing is built on the server. The screen becomes 🎨 Mockup ready.
2. **Mock Mode** gives the dummy data: a switch in the one API client, never in the normal build. A project without it is offered it once, on its first mockup.
3. **Check and approval.** The `mockup-reviewer` compares the mockup with its spec. You approve once per screen; approving the mockup approves its spec too (✅ Spec approved). A change goes into the spec first, then the mockup, and sam asks again. This holds until the screen is connected: a change to an approved mockup brings it back to you.
4. **Connecting**, in the same run: the database change, the endpoints and the tests, as build does; the real check (sam opens the screen as each role, with the real API on the test database); a check that the normal build holds no dummy data; and a review by the `build-reviewer`. Then 🎉 Done. A screen outside the login and roles module waits, approved, until that module is 🎉 Done.

`/sam:build` leaves a 🎨 screen alone and names it in its summary, and connects an approved mockup that isn't connected yet. With no argument it passes over a module whose unfinished screens all wait for a mockup, except the login and roles module, which every other module needs. A project whose pages are made on the server can't have mockups.

### 4.4 Tool: Progress — `/sam:status`

Any time: each step's status, each module's screens (done of total), the open questions and whom they wait for, open bugs, and the next command. It only reads: it never changes a file.

### 4.5 Projects started on 0.1

StudentSync was set up with 0.1 and was moved to 0.2 on 20-Dec-2026. Every 0.2 command except `/sam:status` notices a 0.1 project and offers to upgrade it first, all at once (the steps are in `shared/upgrading-from-0.1.md`):

- **Progress:** 0.1's steps 0–4 done → step 1 done; step 5 done → step 2 done. The progress table in `project.md` gets the 3 new rows.
- **Specs:** the screen files from 0.1's step 4 become specs, and the 0.1 API files (`docs/api/<module>.md`) become the endpoints in each screen's spec, or in `docs/api/shared.md` when two or more screens use them. Each module's specs are then approved on its first `/sam:build`.
- **Files:** each 0.1 screen file and its screenshots folder move into one folder per screen. The file becomes `spec.md`, `desktop-normal.png` becomes `desktop/normal.png`, and the same for `mobile-…`.
- **Screens already built as mockups** are kept, not built again. You approve each one by looking at it, with `/sam:mockup-screen`, which then connects it to the real endpoints. One whose spec an earlier `/sam:build` approved is just connected.
- Nothing is deleted until the module's specs are approved.

---

## 5. A project's `docs/` folder

```
docs/
  project.md                    ← stack, folders, people, standards, step progress
  standards/
    naming-rules.md
    api-rules.md
    db-rules.md
    design-system.md
    code-rules.md               ← where common code lives (asked in the first build)
  domain/
    overview.md
    glossary.md
    entities.md
    business-rules.md
    legal-rules.md
  requirements/
    srs/                        ← SRS copy + its .extracted.md text; samples/ = the business's own papers
    modules.md
    non-functional.md
    open-questions.md           ← every Q- question
    srs-coverage.md
  roles.md
  workflows/
    _index.md
    appointment.md
  screens/
    _index.md                   ← the screen list (init), then each screen's status (build)
    SCR-APT-01-book-appointment/     ← one folder per screen
      spec.md                   ← the screen's spec (build)
      desktop/                  ← its screenshots on desktop: normal.png, empty.png, error.png, …
      mobile/                   ← its screenshots on mobile, with the same names
  database/
    _index.md                   ← every table + relationship diagram + the review result
    tables/
      appointments.md
    schema.sql                  ← or models, for MongoDB
  api/
    shared.md                   ← endpoints that two or more screens use
```

---

## 6. Status and IDs

All statuses and ID formats are defined in `shared/conventions.md`. The main ones:

- **Step progress** lives in `project.md` (template 7.1): ⏳ Waiting · 🔄 Working · ✅ Done.
- **Screen status:**

  ```
  📋 Listed → 📝 Spec written → 🎨 Mockup ready → ✅ Spec approved → 🔨 Building → 🎉 Done
  🎨 Mockup ready: only for a screen made with /sam:mockup-screen, whose mockup waits for your approval. It can also follow ✅ or 🔨; approving it sets ✅ Spec approved. Other screens go from 📝 to ✅
  ✏️ Spec changed: built, then its spec was edited; the next build updates it
  ```

- **IDs:** `BR-07` (business rule), `LR-02` (legal rule), `APT` (module), `F-APT-03` (feature), `NFR-04`, `Q-12` (open question), `Receptionist` (role), `SCR-APT-01` (screen). Endpoints are named by method and path (`POST /api/appointments`). Tests are numbered inside each spec (`T1`, `T2`, …).
- **Bugs:** 🐞 Open · 🔧 Fixed (to test again) · ✅ Closed.

---

## 7. Templates

Every file sam writes starts with a title and a line `> Step <N> · Last updated: <date>`, and ends with a Change History table (`shared/conventions.md` §7).

### 7.1 `docs/project.md`

The real template is `skills/init/templates/project.md`. Filled in, it looks like this:

```markdown
# Project: Hospital Appointment System

> Steps 1–3 · Last updated: 12-Dec-2026 · Set up with sam 0.2.0

An appointment and billing system for a city hospital, for patients, doctors and the front desk.

## Stack
| Item       | Value |
|------------|-------|
| Backend    | .NET 9 Web API |
| Database   | SQL Server |
| Frontend   | React + Vite |
| UI kit     | Metronic |
| Devices    | Desktop + Mobile |
| Locale     | India: ₹, +91, DD-Mon-YYYY |
| Test tools | xUnit, Playwright |

## Folders
| Part     | Path |
|----------|------|
| Frontend | ./frontend |
| Backend  | ./backend |

## People
| Role                                       | Name(s) |
|--------------------------------------------|---------|
| Approver                                   | Samarth |
| Also approve each module's specs (a team)  | — (building alone) |

## Standards
- [Naming rules](standards/naming-rules.md)
- [API rules](standards/api-rules.md)
- [Database rules](standards/db-rules.md)
- [Design system](standards/design-system.md)
- [Code rules](standards/code-rules.md)

## Step Progress
| # | Step | Command | Status | Approved on | Approved by |
|---|------|---------|--------|-------------|-------------|
| 1 | Setup and understanding | `/sam:init` | ✅ Done | 12-Dec-2026 | Samarth |
| 2 | Database | `/sam:db` | 🔄 Working | — | — |
| 3 | Build | `/sam:build` | ⏳ Waiting | — | — |

## Change History
| Date | Change | Reason |
|------|--------|--------|
| 10-Dec-2026 | Created | Step 1 |
```

### 7.2 Screen spec — `docs/screens/SCR-XXX-NN-name/spec.md`

The one place that says everything about a screen. Build writes it, you approve it, and build makes the code follow it. Each screen has its own folder: the spec, and its screenshots split into `desktop/` and `mobile/` (always for showcase screens; for others only when they have screenshots). The screen's code stays one page that adapts to the phone: desktop and mobile are split only in the docs.

````markdown
# SCR-APT-01: Book Appointment

> Step 3 · Last updated: 18-Dec-2026

## 1. Basic Info
| Item         | Value                 |
|--------------|-----------------------|
| Module       | APT (Appointments)    |
| Kind         | Form                  |
| Features     | F-APT-01              |
| Records      | Appointment, Patient  |
| Who can open | Patient, Receptionist |
| Device       | Both                  |
| Design level | showcase              |
| Browser test | Yes (the main flow)   |
| Status       | 🎉 Done               |
| Source       | SRS §4.2              |

## 2. Purpose
Patient or receptionist books an appointment with a doctor.

## 3. Requirements Covered
| Requirement | Met by                                  | Tested by | Status |
|-------------|-----------------------------------------|-----------|--------|
| F-APT-01    | Book button · POST /api/appointments    | T1, T2    | ✅     |
| BR-01       | POST /api/appointments → 409 Slot taken | T3        | ✅     |
| BR-03       | Date field: today to +30 days           | T4        | ✅     |

## 4. Fields
| Field   | Type     | Required | Validation                | Source   | DB Column                     |
|---------|----------|----------|---------------------------|----------|-------------------------------|
| Patient | Search   | Yes      | Must exist                | SRS §4.2 | appointments.patient_id       |
| Doctor  | Dropdown | Yes      | Only active doctors       | SRS §4.2 | appointments.doctor_id        |
| Date    | Date     | Yes      | Today to +30 days (BR-03) | BR-03    | appointments.appointment_date |

## 5. Buttons
| Button | Who sees it           | What happens                                 | Feature  | Rules |
|--------|-----------------------|----------------------------------------------|----------|-------|
| Book   | Patient, Receptionist | (start) → Booked; an SMS goes out (F-APT-05) | F-APT-01 | BR-01 |

## 6. Role Differences
- Patient: the Patient field is filled with self and can't be changed
- Receptionist: can search any patient

## 7. Business Rules
- BR-01: A doctor can't have two appointments in the same time slot

## 8. Messages
| When       | Message                                        |
|------------|------------------------------------------------|
| Success    | "Appointment booked for 12 Dec, 10:00 AM"      |
| Slot taken | "This slot was just booked. Pick another one." |

## 9. Navigation
- Comes from: Dashboard, Appointment List
- Goes to: Appointment Details (after booking)

## 10. Endpoints
Shared: `GET /api/doctors` (Doctor dropdown) → [shared.md](../../api/shared.md)

### POST /api/appointments — Book Appointment
| Item         | Value                    |
|--------------|--------------------------|
| Who can call | Patient, Receptionist    |
| Feature      | F-APT-01                 |
| Tables used  | appointments, time_slots |

Request:
```json
{ "patientId": 101, "doctorId": 5, "appointmentDate": "2026-12-12", "slotId": 3, "reason": "Fever" }
```

Success (201):
```json
{ "success": true, "data": { "appointmentId": 5001, "status": "Booked" }, "message": "Appointment booked for 12 Dec, 10:00 AM" }
```

| Error | When                | Message                                        |
|-------|---------------------|------------------------------------------------|
| 400   | Date is in the past | "Please select today or a future date"         |
| 403   | Not allowed         | "You are not allowed to do this"               |
| 409   | Slot already taken  | "This slot was just booked. Pick another one." |

- Rules checked: BR-01
- After success: status → Booked; an SMS to the patient

## 11. Layout (showcase screens only)
```
┌───────────────────────────────────────────────┐
│ Book an appointment                           │
│ [Doctor ▾  photo · fees]   [Date 📅]          │
│ Free slots:  (10:00) (10:30) (11:00) …        │
│ Reason [_____________________________]        │
│                          [ Book appointment ] │
└───────────────────────────────────────────────┘
```

## 12. Tests
- [x] T1 API: book with valid data → 201, status Booked
- [x] T2 Browser: a patient books a free slot → success message
- [x] T3 API: book a taken slot → 409 (BR-01)
- [x] T4 API: a date in the past → 400 (BR-03)
- [x] T5 Permission: a Doctor calls POST /api/appointments → 403

## 13. Open Questions
The questions live in `docs/requirements/open-questions.md`; this list only points to them.
- Q-14: Can a patient book for a family member?

## 14. Build Record
| Item              | Value |
|-------------------|-------|
| Built on          | 18-Dec-2026 |
| From spec version | 17-Dec-2026 (Change History, row 2) |
| Files             | backend/Controllers/AppointmentsController.cs · frontend/src/pages/appointments/BookAppointment.tsx · tests/… |
| Tests             | 5 of 5 pass |
| Screenshots       | [desktop](desktop/) · [mobile](mobile/): normal, empty, error, slot taken |
| Review            | Module APT: 2 problems found, 2 fixed |

## 15. Bugs
| # | Bug | Found by | Priority | Status |
|---|-----|----------|----------|--------|

## Change History
| Date        | Change                  | Reason  |
|-------------|-------------------------|---------|
| 16-Dec-2026 | Spec written            | Step 3  |
| 17-Dec-2026 | Design level → showcase | Samarth |
````

### 7.3 Table — `docs/database/tables/<table>.md`

```markdown
# Table: appointments

> Step 2 · Last updated: 15-Dec-2026

## Entity
Appointment

## Purpose
Stores every appointment booked by a patient with a doctor.

## Columns
| Column           | Type          | Required | Default | Description          |
|------------------|---------------|----------|---------|----------------------|
| id               | INT (PK)      | Yes      | Auto    | Unique id            |
| patient_id       | INT (FK)      | Yes      | —       | → patients.id        |
| appointment_date | DATE          | Yes      | —       | The day of the visit |
| status           | NVARCHAR(20)  | Yes      | Booked  | From the workflow    |
| + standard columns (created_at, created_by, updated_at, updated_by, is_deleted, is_active) |

## Rules in Database
- BR-01: UNIQUE (doctor_id, appointment_date, slot_id) → no double booking
- INDEX on patient_id, appointment_date → fast search

## Relationships
- patients 1 ── many appointments
- doctors 1 ── many appointments

## Used by Screens
- SCR-APT-01 Book Appointment

## Used by Endpoints
- POST /api/appointments

## Change History
| Date        | Change  | Reason |
|-------------|---------|--------|
| 15-Dec-2026 | Created | Step 2 |
```

### 7.4 Shared endpoints — `docs/api/shared.md`

Endpoints that two or more screens use, written once in the same format as a spec's section 10.

````markdown
# Shared Endpoints

> Step 3 · Last updated: 16-Dec-2026

## GET /api/doctors — Active doctors
| Item            | Value                              |
|-----------------|------------------------------------|
| Who can call    | Patient, Receptionist, Admin       |
| Used by screens | SCR-APT-01, SCR-APT-02, SCR-DOC-01 |
| Tables used     | doctors                            |

Success (200):
```json
{ "success": true, "data": [ { "id": 5, "name": "Dr. Meera Shah", "fees": 500 } ] }
```

## Change History
| Date        | Change  | Reason |
|-------------|---------|--------|
| 16-Dec-2026 | Created | Step 3 |
````

---

## 8. Protection: 3 layers

```
┌──────────────────────────────────────────────────────┐
│ Layer 1: CORE (only the owner changes it)            │
│ The skills, the steps, the checks, the md formats    │
├──────────────────────────────────────────────────────┤
│ Layer 2: PROJECT SETTINGS (each developer changes)   │
│ docs/project.md, docs/standards/*                    │
├──────────────────────────────────────────────────────┤
│ Layer 3: REQUESTS (developers ask, the owner decides)│
│ GitHub issues and pull requests                      │
└──────────────────────────────────────────────────────┘
```

- **Layer 1:** sam lives in the owner's GitHub repo. Developers install it; edits to their installed copy are replaced on the next update. Only the owner releases new versions.
- **Layer 2:** developers customize through their own project's files: naming rules, API rules, DB rules, design system, stack. The skills read these files and follow them.
- **Layer 3:** anything the settings can't do is asked for as an issue or pull request. The owner approves or rejects it, then releases a new version.

**Locked rules (settings can't turn these off):**
- The database review by a second agent, before the database is approved (step 2)
- A screen's spec is approved before its server code is written; a mockup with dummy data may come first, and is approved together with its spec (step 3)
- The spec comes first: code never does something its spec doesn't say
- The maker is never the checker
- The md file formats and IDs

---

## 9. sam's own folder

```
sam/
  .claude-plugin/
    plugin.json               ← name, version
    marketplace.json          ← lets developers install sam from GitHub
  shared/                     ← read by every skill
    rules.md                  ← the core: talk simply, golden rules, sources, safety, saving, approval
    running-again.md          ← read only when a step runs again
    writing-questions.md      ← read only when a question is written
    answering-questions.md    ← read only when answers to questions are applied
    moving-up.md              ← read only when a part goes to a stronger model
    upgrading-from-0.1.md     ← read only for a project set up with sam 0.1
    conventions.md            ← IDs, statuses, dates, file headers, folders, a spec's sections (locked formats)
    reading-documents.md      ← how to find and read an SRS (PDF, Word, md, images)
    templates/
      open-questions.md
  scripts/                    ← Python, standard library only
    docx_to_md.py             ← Word → text, keeping numbers, tables, footnotes, comments, pictures
    pdf_to_md.py              ← PDF → text with page markers (uses pdftotext)
    srs_check.py              ← has the SRS changed since sam read it?
    check_links.py            ← do all links between sam's documents go both ways?
    tests/
  skills/
    init/
      SKILL.md
      templates/              ← project, overview, glossary, entities, business-rules, legal-rules,
                                 modules, non-functional, srs-coverage, roles, workflows, screens-index
      defaults/               ← default standards, copied into each project
    db/
      SKILL.md
      templates/table.md
    build/
      SKILL.md
      templates/              ← screen (the spec), shared-endpoints
    mockup-screen/SKILL.md    ← step 3, for the screens you pick: mockup, approval, connecting
    status/SKILL.md
  agents/
    init-reviewer.md          ← step 1: everything init wrote, against the SRS
    db-reviewer.md            ← step 2: the 6 database checks
    build-reviewer.md         ← step 3: each module's code, and the screens a mockup run connected, against their specs
    mockup-reviewer.md        ← step 3: each run's mockups, against their specs
    expert.md                 ← any step: works out one hard part on a stronger model
  PLAN.md                     ← this file
  README.md                   ← for GitHub visitors: install, then type the next command
```

---

## 10. Build roadmap

Each phase: build the skill with its reviewer → test it on an SRS → you approve → next phase.

- [x] **0.1:** the plan, and steps 0–4 with `status` (built and tested on a practice SRS, 10–12-Dec-2026)
- [ ] **This redesign** (20-Dec-2026): approved
- [x] **0.2.0-alpha.1** (20-Dec-2026): the shared rules for 3 steps (`rules.md` split into a core and files read only when needed), the conventions, the default standards, the project template, the README, and `check_links.py` for one folder per screen. StudentSync moved to the 0.2 layout
- [x] **0.2.0-alpha.2** (20-Dec-2026): `/sam:build` written (the skill, the templates of a screen spec and of the shared endpoints, the build reviewer). Followed by hand on StudentSync's login module: 3 of its 4 screens 🎉 Done, 70 API tests and the login browser test passing
- [x] **0.2.0-alpha.3** (21-Dec-2026): 0.1.0's step commands 1–4 and their reviewers removed, so the command list is short; steps 1–4 wait for Phase 1 (or sam 0.1.0)
- [x] **0.2.0-alpha.4** (24-Dec-2026): `/sam:mockup-screen` with its reviewer: for the screens you pick, a mockup on dummy data first, then connected to the API. Reviewed and tested; still to run from start to end on a real project
- [ ] **Phase 1, `/sam:init`:** steps 0–4 merged into one skill with one reviewer; the screen list with key fields and design levels. Test on the practice SRS ("Shiksha Coaching Classes")
- [ ] **Phase 2, `/sam:db`** with the db reviewer. Test
- [ ] **Phase 3, `/sam:build`** (written in alpha.2; still to run as the installed command, with its reviewer) with screen specs, shared endpoints, design levels, fast tests, the build reviewer and the upgrade from 0.1 (section 4.5). Test on StudentSync, a real project started on 0.1
- [ ] **Phase 4, release 0.2.0:** `/sam:status` for 3 steps, the old commands removed, the README's status line updated
- **Later, only if needed:** deployment; a change-request tool (editing a spec and rebuilding covers most changes)

---

## 11. Still to decide

- **A plain `/sam` command** instead of `/sam:status`: check whether Claude Code allows a plugin command without the `:name` part.
- **GitHub repo:** public (anyone can install) or private (only invited developers).
- **Test on a real SRS** as well as the practice one.

---

## 12. Left to the builder

- How to fit steps 0–4 into one init skill without losing what their tests taught: the question limits (rules §10), "who sees what", the "not decided" list, the rule for an SRS that disagrees with itself, the screens people forget.
- How build records the spec version a screen was built from (the date and Change History row, or a hash from a script).
- How showcase screenshots are taken (Playwright, from the project's test tools).
- How each stack's migrations are made (EF Core migrations, Prisma, Flyway, …).
