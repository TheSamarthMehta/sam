# sam — Spec → Approve → Make

> The master plan for the **sam** skills. Every decision we agreed on is written here.
> Last updated: 11-Dec-2026 · Version 0.1.0 (Phase A built)

---

## 1. What sam is

sam is a set of Claude Code skills that takes **any** software project from its SRS to a live app, one step at a time:

- **Spec:** understand the business, the requirements, the users, the screens, the database and the APIs
- **Approve:** you check and approve every step before the next one starts
- **Make:** build, test and deploy, one screen at a time

It works for any stack. Each project describes its own stack in `docs/project.md`, and the skills follow it.

The exact formats (IDs, statuses, file headers) are in `shared/conventions.md`, and the rules every skill follows are in `shared/rules.md`. If this plan and those files ever disagree, those files win.

---

## 2. Golden rules

1. **Only md files.** No Jira. Everything is tracked in md files inside the project's `docs/` folder.
2. **Everything is linked.** Every item has an ID, and files refer to each other by ID, in both directions: feature ↔ rule ↔ question ↔ screen ↔ table ↔ API ↔ test.
3. **Any project, any stack.** Every skill reads `docs/project.md` first and adapts (SQL Server or MongoDB, .NET or Express, …).
4. **The maker is never the checker.** Every step that writes documents or code (steps 1–8) is checked by its own reviewer agent before you see it, so there are no separate checking steps.
5. **Nothing moves forward without approval.** Each step must be approved before the next one starts. Steps 7 and 8 go screen by screen: a screen's development starts as soon as that screen is approved.
6. **Ask, don't guess.** When something is unclear, the skill asks you or writes it down as an open question. A guess is always marked "(assumed)", with a question to confirm it.
7. **Only what was asked.** No extra features, screens, fields, APIs or packages.
8. **The right model for the work.** Each step runs on the model and effort its work needs, and tells you which (section 3). Opus only where a mistake is expensive; Sonnet for most work; Haiku for simple reading.

---

## 3. The steps (0–9)

Ten steps, one after another. Every step that writes documents or code checks its own work with a reviewer agent before you approve it. Two tools work at any time.

| # | Step | Skill | Reads | Writes |
|---|---|---|---|---|
| 0 | Setup | `/sam:init` | Your answers, the project's manifest files | `docs/project.md`, `docs/standards/*` |
| 1 | Domain knowledge | `/sam:learn-domain` (learn-domain-reviewer agent) | SRS, the business's papers, your answers, web | `docs/domain/*`, `docs/requirements/open-questions.md`, `docs/requirements/srs/` |
| 2 | Requirements | `/sam:read-srs` (read-srs-reviewer agent) | SRS (PDF/Word/md), domain | `docs/requirements/*` (modules, non-functional, open questions, srs-coverage) |
| 3 | Users & workflows | `/sam:map-users` (map-users-reviewer agent) | Requirements, domain | `docs/roles.md`, `docs/workflows/*` |
| 4 | Screen list | `/sam:list-screens` (list-screens-reviewer agent) | All of the above | `docs/screens/*` |
| 5 | Database design | `/sam:design-db` (design-db-reviewer agent: 6 checks) | Domain, roles, workflows, screens | `docs/database/*` + DB column in each screen |
| 6 | API list | `/sam:define-apis` (define-apis-reviewer agent) | Screens, database, roles, workflows | `docs/api/*` + APIs in each screen |
| 7 | Mockups & approval | `/sam:build-mockup` (build-mockup-reviewer agent), then `/sam:review-screen` | Screen, API, design system, your feedback | Screen code in Mock Mode, mock JSON, screenshots, review rounds + approval in the screen md |
| 8 | Build & test | `/sam:build-screen` (build-screen-reviewer agent) | Approved screen, table and API md, roles, workflows | Real DB + API, screen switched to real, tests, bugs in the screen md |
| 9 | Deployment | `/sam:deploy` | Hosting settings in `project.md` | Live app, `docs/releases/*` |
| Tool | Change requests | `/sam:change-request` | All linked md files | `docs/change-requests/*` |
| Tool | Progress | `/sam:status` | All md files | Shows what's done and what's next |

> **Why 10 steps** (decided 11-Dec-2026; there were 15 before): the checking steps (database verification, code review) became reviewer agents inside their steps; roles and workflows, mockups and approval, and development and testing became one step each; change requests became a tool you can use any time.

### Model and effort

Each step runs on the model and effort its work needs, to save your usage, and tells you which when it starts. The step's skill and its reviewer each set their own (`model` and `effort` in their frontmatter).

| Step | Model · effort | Its reviewer | Why |
|---|---|---|---|
| 0 Setup | Sonnet · medium | — | Asks questions, fills in templates |
| 1 Domain knowledge | Sonnet · high | Sonnet · high | Careful reading, the interview, research |
| 2 Requirements | Sonnet · high | **Opus** · high | Every later step builds on the requirements |
| 3 Users & workflows | Sonnet · high | Sonnet · high | Follows from the requirements |
| 4 Screen list | Sonnet · high | Sonnet · high | Follows from the requirements and workflows |
| 5 Database design | **Opus** · high | **Opus** · high | The costliest thing to get wrong |
| 6 API list | Sonnet · high | Sonnet · high | Follows from the screens and the database |
| 7 Mockups & approval | Sonnet · high | Sonnet · high | Screen code from a clear spec |
| 8 Build & test | Sonnet · high | **Opus** · high | Code from a clear spec; the check covers security, permissions and rules |
| 9 Deployment | Sonnet · high | — | A checklist, then commands |
| Change requests | **Opus** · high | — | Must find everything a change touches |
| Status | Haiku · low | — | Only reads |

- **Tested on 11-Dec-2026:** Claude Code switches to the command's model when you type the command, also in auto mode and plan mode. An agent runs on its own model, or on the one the step asks for when it starts it, and names that model correctly.
- The switch for a typed command lasts one turn: when you answer in a new message, Claude Code is back on your own model. So steps set to Opus do their main work in an agent set to Opus.
- An agent that finishes in the background also starts a new turn. In the 11-Dec test, the work after step 1's review ran on Opus instead of Sonnet and cost $2.43, more than the whole Sonnet part ($1.95). So steps start every agent with `run_in_background: false` and ask with AskUserQuestion, which keeps the step in one turn. Tested: an agent started that way kept its step on its own model.
- The model can't see the switch (its instructions keep naming your session's model), so sam tells you what each step is **set to**.
- A good default model for sam work is Sonnet with high effort (type `/model`). sam moves up to Opus where it matters.
- **When one part is harder than usual, sam decides by itself to move just that part one level up** (Sonnet → Opus high → Opus xhigh). It hands the part to the **expert agent** with the stronger model, writes the result itself, and tells you: "⬆️ The GST rules: worked out on Opus, high effort, because they mix tax rates and discounts." Hard means calculations with money, tax or dates, legal duties, design choices with trade-offs, rules that don't fit together, or a mistake that came back after a fix. Unclear information is not hard: it becomes a question for the client, because a stronger model can't know what the client meant. At most 2 parts per run go up without asking; never Fable or max effort unless you ask, because they can cost extra.
- Every agent names the model it actually ran on, so the Review and Moved-up lines show the real model.

---

## 4. Each step in short

### 0. Setup — `/sam:init`
- Looks only at the project's manifest files (`package.json`, `*.csproj` …) to suggest the stack. Never opens `.env`, `appsettings*.json` or other files that may hold passwords
- Asks: project name and one-line purpose, backend, database, frontend, UI kit, devices, locale, the step approver and the screen reviewers. Hosting is asked in step 9
- Creates `docs/project.md` and `docs/standards/`; each later step creates its own folder
- Copies the default standards into `docs/standards/`, where the project can change them
- If setup was stopped halfway, running `/sam:init` again finishes it

### 1. Domain knowledge — `/sam:learn-domain`
- **Overview:** what the business does, where it works, its size, who decides what on the client side, its daily processes and today's problems
- **Glossary:** business words and their meanings
- **Main things (entities):** Patient, Doctor, Appointment …, how each is identified, and whether it holds personal data
- **Business rules:** "A doctor cannot have two appointments in the same slot", with worked examples for calculations
- **Legal rules:** data privacy (in India the DPDP Act: anyone under 18 is a child), tax (GST only where it applies), industry laws
- Sources: the SRS, the business's own forms and registers, questions to you (one topic at a time), web research

### 2. Requirements — `/sam:read-srs`
- Reads the SRS (PDF, Word or md) part by part, saving as it goes
- Modules → features, each linked to its rules and questions (both ways, checked by `scripts/check_links.py`)
- **Unclear or missing points → questions for the client** (the most valuable part), about 40 in all steps together, with safe defaults marked "(assumed)"; each question names who can answer it. Questions follow rules §10: nothing the SRS or the setup already answers, no money, tax or approval decision assumed (technical targets may be), one question with numbered items instead of many of the same shape, also across steps, and a list of guesses confirmed in one go
- Non-functional requirements with measurable targets: speed, security, devices, constraints
- A coverage check: every requirement of the SRS, and everything from step 1, has somewhere to go

### 3. Users & workflows — `/sam:map-users`
- **Roles**, with a description of each
- **Permissions table:** role × feature
- **User count:** total users, and users online at the same time
- **Workflows:** everything that moves through stages (Appointment, Bill, Leave request, …), with a flow diagram for each
- For every move: who does it (a role from the table above), and what happens automatically (SMS sent, bill created, …)
- Files: `docs/roles.md` (roles, users, who sees which records, and one permissions table per module: ✅ may · — may not · ? not decided) and `docs/workflows/` (an index, and one file per entity: stages, moves, a Mermaid diagram, what must never happen, and what isn't decided yet)
- Checks: money, approvals, deleting and seeing others' records are never guessed; separation of duties (who takes money isn't the only one who can refund it); every stage can be reached and left; each move's role may use its feature. `scripts/check_links.py` checks that every role exists, that every feature has a permissions row matching its "Used by", the moves, and that "Who sees what" names real roles and entities
- Tested on the practice SRS on 11-Dec-2026 (7 roles, 129 permission rows, 8 workflows, approved). Its findings added "Who sees what", the "Not decided" list, the rule for an SRS that disagrees with itself, and the question limits of rules §10

### 4. Screen list — `/sam:list-screens`
- One md file per screen (template in 7.2), from the features, the permissions and the workflows: who can open it, the records it shows, the main fields, the buttons (each with its feature, the roles that see it and the rules it checks), the role differences, the messages and the navigation
- An index, `docs/screens/_index.md`: every screen and its status, one table per module
- Reminds you of the screens people forget: login, forgot/change password, user accounts, master lists, settings, and a home screen for each role. Dashboards, reports and "My profile" that no source asks for are proposed in a question, not added
- Items that aren't screens (messages, automatic jobs, documents such as receipts, links with other systems) are listed under "Not screens"
- The menu for each role
- Screens that show the same records to the same roles with only another filter or view are one screen; a feature needs a button only when pressing something does it; a feature nobody has asked for yet, and a move whose outcome isn't decided, get a question, not a screen or made-up behaviour
- Checks: every workflow move made by a role is a button; nobody sees a button they may not use or a record they may not see. `scripts/check_links.py` checks that every role reaches each feature it may use on a screen it can open, that buttons and menus follow the permissions table and "Who sees what", that each screen file matches its index row, and that "Goes to" and "Comes from" agree between screens

### 5. Database design — `/sam:design-db`
- One md file per table (or per collection, for MongoDB)
- Relationship diagram in `_index.md`
- Standard columns in every table: `id`, `created_at`, `created_by`, `updated_at`, `updated_by`, `is_deleted`, `is_active`
- Business rules enforced in the DB (unique keys, …)
- Master tables instead of hard-coded values
- Names follow `docs/standards/naming-rules.md`
- Script: `schema.sql` (SQL databases) or models (MongoDB)
- Fills the **DB Column** in every screen file

Before you see the design, the **design-db-reviewer agent** runs 6 checks:
1. **Screen check:** every screen field has a column
2. **Requirement check:** every requirement is covered by a table
3. **Workflow check:** every status can be stored
4. **Roles check:** roles and permissions can be stored
5. **Future check:** "what if" questions (a 2nd branch, a tax change, 10 lakh rows, …)
6. **Quality check:** money and text types as `docs/standards/db-rules.md` says, standard columns, naming rules, indexes

Result: ❌ **Must fix** → sam fixes the design and the reviewer checks again, until everything passes · ⚠️ **Client decision** → a new `Q-` question in `docs/requirements/open-questions.md` (Related: the screen IDs), and each affected screen lists it. The result goes in the "Review" line of `docs/database/_index.md`.

### 6. API list — `/sam:define-apis`
- One md file per module
- For every API: who can call it, which screen uses it, tables, request, response, errors, business rules, what happens after success
- Common rules for all APIs in `docs/standards/api-rules.md`
- Checks: every button and dropdown has an API · API permissions match the roles table

### 7. Mockups & approval — `/sam:build-mockup`, then `/sam:review-screen`
One screen at a time: sam builds it with dummy data → you and your friend give feedback → sam fixes it → you both approve.
- **Common code first.** Before the first screen, sam looks at the project's folders and asks (header `Common code`): "I'll keep common code (UI components, API calls, helpers, constants) in separate folders, so every screen stays small and easy to read: <folders>. OK?" → **Yes, keep it separate** (recommended) / **Use other folders**. The answer goes into `docs/standards/code-rules.md`, the common pieces are built first, and every screen uses them
- **Build** (`/sam:build-mockup`): the mockup **is the real screen** in "Mock Mode", built in the project's own frontend with its own UI kit
- Data comes from mock JSON files shaped exactly like the API responses
- Realistic data (Indian names, +91 phones, ₹ amounts), the same records across screens
- Every state: normal, empty, loading, error, validation, and each role's view
- A mock toolbar to switch state and role
- Desktop and mobile
- The **build-mockup-reviewer agent** compares the screen with its md file and saves screenshots (desktop + mobile, every state)
- **Review** (`/sam:review-screen`): feedback recorded in the screen md, round by round
- Each piece of feedback gets a type: **mockup only**, **API change** or **DB change** (DB changes go back through steps 5 → 6 → 7)
- Approval needs **every screen reviewer** listed in `project.md`
- After approval the screen is **locked**. Changes only through a change request.
- Step 8 can start on each screen as soon as it is approved

### 8. Build & test — `/sam:build-screen`
One screen fully finished at a time: tables → APIs → rules & permissions → switch mock → real → tests → review → fix.
- Order: login & roles → masters → main screens → reports & dashboards
- Follows `project.md` and every file in `docs/standards/`
- All shared code and values come from the common folders in `code-rules.md`: nothing is copied between screens, and no fixed values (statuses, messages, limits) are typed inside a screen
- **Tests:** API tests · permission tests (every role × every API) · workflow tests · browser tests (desktop + mobile) · your own checklist
- A separate test database, never real data
- The **build-screen-reviewer agent** checks the code: the API matches the API md, permissions, validations, naming, basic security, copied code, fixed values inside screens, and common code that wasn't used
- Bugs recorded in the screen md; fix → test again
- All old tests run again after every change
- Development checklist in the screen md
- **Done** only when all tests pass, there are no open 🔴 high bugs, and you checked it yourself

### 9. Deployment — `/sam:deploy`
- **Only when you type the command.** Never automatic.
- Asks where to host, if `project.md` still says `(decide later)`
- Checklist first: screens done, tests pass, no high bugs, no passwords in code, **Mock Mode OFF**, backup taken, error logging on
- Deploy → open the live site and check it → broken? **Roll back** to the old version
- Release notes in `docs/releases/vX.Y.md`
- 3 environments: development, test, live

### Tool: Change requests — `/sam:change-request`
Not a step: use it any time after step 2, whenever something already approved has to change.
- **Bug** = doesn't work as approved → the Bugs section. **Change** = we want something different → a CR file.
- **Impact analysis:** follows the IDs to find every affected requirement, rule, role, screen, table, API, workflow and test
- You decide: approve / later / reject
- Approved CRs go through the same steps, only for the affected parts, with the same reviewer agents (text-only changes take a shortcut)
- Every touched file gets a Change History row naming the CR

### Tool: Progress — `/sam:status`
- Any time: every step's status, the open questions and whom they wait for, screens, bugs and change requests, and the next command
- It only reads: it never changes a file

---

## 5. A project's `docs/` folder

```
docs/
  project.md                    ← stack, people, hosting, standards, step progress
  standards/
    naming-rules.md
    api-rules.md
    db-rules.md
    design-system.md
    code-rules.md               ← where common code lives (confirmed in step 7)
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
    open-questions.md           ← every Q- question, from every step
    srs-coverage.md
  roles.md
  workflows/
    appointment.md
  screens/
    _index.md                   ← every screen + its status, what isn't a screen, each role's menu
    SCR-APT-01-book-appointment.md
    SCR-APT-01/                 ← screenshots
  database/
    _index.md                   ← every table + relationship diagram + the review result
    tables/
      appointments.md
    schema.sql                  ← or models, for MongoDB
  api/
    _index.md
    appointments.md
  releases/
    v1.0.md
  change-requests/
    _index.md
    CR-001-online-consultation.md
```

---

## 6. Status and IDs

All statuses and ID formats are defined in `shared/conventions.md`. The main ones:

- **Step progress** lives in `project.md` (template 7.1): ⏳ Waiting · 🔄 Working · ✅ Done.
- **Screen status:**

  ```
  📝 Draft → 🗄️ DB Mapped → 🔌 APIs Defined → 🟡 Mockup Ready → ✅ Approved → 🔨 In Dev → 🧪 Testing → 🎉 Done
  ```

- **IDs:** `BR-07` (business rule), `LR-02` (legal rule), `APT` (module), `F-APT-03` (feature), `NFR-04`, `Q-12` (open question), `Receptionist` (role), `SCR-APT-01` (screen), `CR-001` (change request).
- **Bugs:** 🐞 Open · 🔧 Fixed (to test again) · ✅ Closed. **Change requests:** ⏳ Waiting for decision · ✅ Approved · 🔨 In progress · 🎉 Done · ⏸️ Later · ❌ Rejected.

---

## 7. Templates

Every file sam writes starts with a title and a line `> Step <N> · Last updated: <date>`, and ends with a Change History table (`shared/conventions.md` §7).

### 7.1 `docs/project.md`

The real template is `skills/init/templates/project.md`. Filled in, it looks like this:

```markdown
# Project: Hospital Appointment System

> Steps 0–9 · Last updated: 12-Dec-2026 · Set up with sam 0.1.0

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
| Role | Name(s) |
|------|---------|
| Step approver | Samarth |
| Screen reviewers (all must approve) | Samarth, Friend |

## Hosting
| Part     | Where |
|----------|-------|
| Frontend | (decide later) |
| Backend  | (decide later) |
| Database | (decide later) |

## Standards
- [Naming rules](standards/naming-rules.md)
- [API rules](standards/api-rules.md)
- [Database rules](standards/db-rules.md)
- [Design system](standards/design-system.md)
- [Code rules](standards/code-rules.md)

## Step Progress
| # | Step | Command | Status | Approved on | Approved by |
|---|------|---------|--------|-------------|-------------|
| 0 | Setup | `/sam:init` | ✅ Done | 10-Dec-2026 | Samarth |
| 1 | Domain knowledge | `/sam:learn-domain` | ✅ Done | 12-Dec-2026 | Samarth |
| 2 | Requirements | `/sam:read-srs` | 🔄 Working | — | — |
| 3 | Users & workflows | `/sam:map-users` | ⏳ Waiting | — | — |
| … | … | … | … | … | … |

## Change History
| Date | Change | Reason |
|------|--------|--------|
| 10-Dec-2026 | Created | Step 0 |
```

### 7.2 Screen — `docs/screens/SCR-XXX-NN-name.md`

Step 4 writes sections 1–8 and 10, with the DB Column `—` and "Step N fills this" in sections 9 and 11–14. Steps 5–8 fill in the rest: the example shows them filled.

```markdown
# SCR-APT-01: Book Appointment

> Step 4 · Last updated: 14-Dec-2026

## 1. Basic Info
| Item         | Value                 |
|--------------|-----------------------|
| Module       | APT (Appointments)    |
| Kind         | Form                  |
| Features     | F-APT-01              |
| Records      | Appointment, Patient  |
| Who can open | Patient, Receptionist |
| Device       | Both                  |
| Status       | 📝 Draft              |
| Source       | SRS §4.2              |

## 2. Purpose
Patient or receptionist books an appointment with a doctor.

## 3. Fields
| Field   | Type     | Required | Validation                | Source   | DB Column                     |
|---------|----------|----------|---------------------------|----------|-------------------------------|
| Patient | Search   | Yes      | Must exist                | SRS §4.2 | appointments.patient_id       |
| Doctor  | Dropdown | Yes      | Only active doctors       | SRS §4.2 | appointments.doctor_id        |
| Date    | Date     | Yes      | Today to +30 days (BR-03) | BR-03    | appointments.appointment_date |

## 4. Buttons
| Button | Who sees it           | What happens                                  | Feature  | Rules |
|--------|-----------------------|-----------------------------------------------|----------|-------|
| Book   | Patient, Receptionist | (start) → Booked; an SMS goes out (F-APT-05)  | F-APT-01 | BR-01 |

## 5. Role Differences
- Patient: Patient field is filled with self and can't be changed
- Receptionist: can search any patient

## 6. Business Rules
- BR-01: A doctor can't have two appointments in the same time slot

## 7. Messages
| When       | Message                                        |
|------------|------------------------------------------------|
| Success    | "Appointment booked for 12 Dec, 10:00 AM"      |
| Slot taken | "This slot was just booked. Pick another one." |

## 8. Navigation
- Comes from: Dashboard, Appointment List
- Goes to: Appointment Details (after booking)

## 9. APIs Used
| API                        | For                 |
|----------------------------|---------------------|
| GET /api/doctors           | Doctor dropdown     |
| POST /api/appointments     | Book button         |

## 10. Open Questions
The questions live in `docs/requirements/open-questions.md`; this list only points to them.
- Q-14: Can a patient book for a family member?

## 11. Mockup & Approval
- Mockup route: /mockups/SCR-APT-01
- Screenshots: [desktop](SCR-APT-01/desktop-normal.png) · [mobile](SCR-APT-01/mobile-normal.png)

### Review Rounds
| Round | Date        | Feedback                       | Type        | Status  |
|-------|-------------|--------------------------------|-------------|---------|
| 1     | 12-Dec-2026 | Show doctor's fees in dropdown | API change  | ✅ Done |

### Approval
| Reviewer | Approved | Date |
|----------|----------|------|
| Samarth  | ⏳       | —    |
| Friend   | ⏳       | —    |

## 12. Development
- [ ] Database tables created
- [ ] APIs built
- [ ] Permissions added
- [ ] Switched from mock to real API
- [ ] Code review passed

## 13. Test Cases
- [ ] Book with valid data → success message
- [ ] Book an already-taken slot → error message (BR-01)
- [ ] Patient cannot see other patients in search

## 14. Bugs
| # | Bug | Found by | Priority | Status |
|---|-----|----------|----------|--------|

## Change History
| Date        | Change  | Reason |
|-------------|---------|--------|
| 14-Dec-2026 | Created | Step 4 |
```

### 7.3 Table — `docs/database/tables/<table>.md`

```markdown
# Table: appointments

> Step 5 · Last updated: 15-Dec-2026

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

## Used by APIs
- POST /api/appointments

## Change History
| Date        | Change  | Reason |
|-------------|---------|--------|
| 15-Dec-2026 | Created | Step 5 |
```

### 7.4 API module — `docs/api/<module>.md`

````markdown
# APIs: Appointments

> Step 6 · Last updated: 16-Dec-2026

## POST /api/appointments — Book Appointment

| Item           | Value                     |
|----------------|---------------------------|
| Who can call   | Patient, Receptionist     |
| Feature        | F-APT-01                  |
| Used by screen | SCR-APT-01                |
| Tables used    | appointments, time_slots  |

### Request
```json
{ "patientId": 101, "doctorId": 5, "appointmentDate": "2026-12-12", "slotId": 3, "reason": "Fever" }
```

### Success Response (201)
```json
{ "success": true, "data": { "appointmentId": 5001, "status": "Booked" }, "message": "Appointment booked for 12 Dec, 10:00 AM" }
```

### Errors
| Code | When                | Message                                    |
|------|---------------------|--------------------------------------------|
| 400  | Date is in the past | "Please select today or a future date"     |
| 403  | Not allowed         | "You are not allowed to do this"           |
| 409  | Slot already taken  | "This slot was just booked. Pick another." |

### Business Rules Checked
- BR-01: No double booking

### After Success
- Status → Booked
- SMS sent to patient

## Change History
| Date        | Change  | Reason |
|-------------|---------|--------|
| 16-Dec-2026 | Created | Step 6 |
````

### 7.5 Change request — `docs/change-requests/CR-NNN-name.md`

```markdown
# CR-001: Online Consultation

> Change request · Last updated: 05-Jan-2027

| Item     | Value                                 |
|----------|---------------------------------------|
| Asked by | Client                                |
| Date     | 05-Jan-2027                           |
| Reason   | Patients from other cities want video |
| Priority | 🟡 Medium                             |
| Status   | ⏳ Waiting for decision               |

## What changes
Patients can choose "Online consultation" when booking.

## Impact Analysis
| Area         | What changes                                     |
|--------------|--------------------------------------------------|
| Requirements | F-APT-01 (changed), F-APT-09 (new)               |
| Rules        | BR-01                                            |
| Roles        | Patient                                          |
| Screens      | SCR-APT-01 (new "Type" field), SCR-APT-03        |
| Database     | appointments → new column consultation_type      |
| APIs         | POST /api/appointments (new field)               |
| Workflow     | New status "Video Link Sent"                     |
| Tests        | 6 to update, 4 new                               |

## Size
🟡 Medium (about 2–3 days)

## Decision
✅ Approved / ⏸️ Later / ❌ Rejected — reason:

## Work
- [ ] Requirements updated
- [ ] DB changed + verified
- [ ] API updated
- [ ] Mockup updated + approved
- [ ] Developed + tested
- [ ] Deployed

## Change History
| Date        | Change  | Reason |
|-------------|---------|--------|
| 05-Jan-2027 | Created | CR-001 |
```

### 7.6 Release notes — `docs/releases/vX.Y.md`

```markdown
# Release v1.0 — 20-Dec-2026

> Step 9 · Last updated: 20-Dec-2026

## New screens
- SCR-APT-01 Book Appointment

## Bugs fixed
- Booking in the past was allowed

## Database changes
- New table: appointments

## Change requests included
- —

## Change History
| Date        | Change  | Reason  |
|-------------|---------|---------|
| 20-Dec-2026 | Created | Step 9  |
```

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
- The database review by a second agent, before the database design is approved (step 5)
- Approval of a screen before its development (step 7 before step 8)
- The deploy checklist, including Mock Mode OFF (step 9)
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
    rules.md                  ← talk simply, golden rules, sources, safety, approval, re-runs
    conventions.md            ← IDs, statuses, dates, file headers (locked formats)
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
      templates/project.md
      defaults/               ← default standards, copied into each project
    learn-domain/
      SKILL.md
      templates/              ← overview, glossary, entities, business-rules, legal-rules
    read-srs/
      SKILL.md
      templates/              ← modules, non-functional, srs-coverage
    status/SKILL.md
    map-users/
      SKILL.md
      templates/              ← roles, workflows-index, workflow
    list-screens/
      SKILL.md
      templates/              ← screens-index, screen
    design-db/                ← later phases, like the rest below
      SKILL.md
      templates/table.md
    define-apis/
      SKILL.md
      templates/api.md
    build-mockup/SKILL.md
    review-screen/SKILL.md
    build-screen/SKILL.md
    deploy/
      SKILL.md
      templates/release.md
    change-request/
      SKILL.md
      templates/cr.md
  agents/                     ← one reviewer for each step that writes documents or code (steps 1–8)
    learn-domain-reviewer.md  ← step 1
    read-srs-reviewer.md      ← step 2
    map-users-reviewer.md     ← step 3
    list-screens-reviewer.md  ← step 4
    design-db-reviewer.md     ← step 5: the 6 database checks (later phases, like the rest below)
    define-apis-reviewer.md   ← step 6
    build-mockup-reviewer.md  ← step 7: compares each screen with its md file, takes screenshots
    build-screen-reviewer.md  ← step 8: checks the code
    expert.md                 ← any step: works out one hard part on a stronger model
  PLAN.md                     ← this file
  README.md                   ← for GitHub visitors
```

---

## 10. Build roadmap

Each phase: build the skills, each with its reviewer agent → review them → test them on an SRS → you approve → next phase.

- [x] **Plan:** this file
- [x] **Phase A, foundation:** `init`, `learn-domain`, `read-srs`, `status`, with a reviewer agent for steps 1 and 2 (built, reviewed, and tested on a practice SRS as PDF and as Word)
- [ ] **Phase B, users & screens:** `map-users` (built and tested 11-Dec-2026, with its reviewer), `list-screens` (built and tested 12-Dec-2026, with its reviewer; fixes from the test added the same day)
- [ ] **Phase C, data:** `design-db`, `define-apis`
- [ ] **Phase D, design:** `build-mockup`, `review-screen`
- [ ] **Phase E, build:** `build-screen` (with its tests)
- [ ] **Phase F, release:** `deploy`, `change-request`
- [ ] **Publish:** upload to GitHub, install it in a fresh project, run the full flow once

---

## 11. Still to decide

- Test Phase A again on your own SRS when you have one (so far it was tested on a practice SRS, "Shiksha Coaching Classes")
- GitHub repo: public (anyone can install) or private (only invited developers); then add a LICENSE
- Online preview link for mockups: skipped for now (you develop alone); could be added later as an optional skill
