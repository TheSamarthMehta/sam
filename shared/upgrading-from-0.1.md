# Upgrading a project started with sam 0.1

Read this when `docs/project.md` shows a project set up with sam 0.1: its Step Progress table has 0.1's rows 0–9 (`/sam:learn-domain`, `/sam:read-srs` …).

Every command except `/sam:status` offers the upgrade before anything else (AskUserQuestion, header `Upgrade`): "This project was set up with sam 0.1. Move it to sam 0.2 first? Nothing is deleted, and your answers and IDs stay." → **Upgrade now** / **Not now**. On **Not now**, stop: 0.2's commands don't run on a 0.1 project. `/sam:status` only says that the project needs the upgrade, and which command does it.

The upgrade is done all at once, in this order, and checked with `check_links.py` at the end. All IDs, answers and Sources stay as they are.

## 1. Progress and people

In `docs/project.md`:

- The Step Progress table gets the 3 rows of `conventions.md` §3. 0.1's steps 0–4 all ✅ Done → step 1 ✅ Done, with the date and approver of 0.1's step 4. 0.1's step 5 ✅ Done → step 2 ✅ Done, the same way. A step whose 0.1 steps aren't all done → 🔄 Working; one not started → ⏳ Waiting. Below the table, one line says how the 0.1 steps were mapped.
- The header becomes `> Steps 1–3 · Last updated: <date> · Set up with sam 0.1.0 · moved to sam 0.2.0 on <date>`.
- The People table: `Step approver` becomes `Approver`, and `Screen reviewers` becomes `Also approve each module's specs (a team)`, or `— (building alone)` when nobody else approves.
- A Change History row: `| <date> | Moved to sam 0.2 | Move to sam 0.2 |`.

## 2. Screens

- **One folder per screen.** Each 0.1 screen file `docs/screens/SCR-XXX-NN-name.md` and its screenshots folder `docs/screens/SCR-XXX-NN/` move into `docs/screens/SCR-XXX-NN-name/`: the file becomes `spec.md`, `desktop-normal.png` becomes `desktop/normal.png`, and the same for `mobile-…`. Every link to them is updated, also in the project's own scripts that write screenshots.
- **The spec's sections** (`conventions.md` §8), filled in only from what the 0.1 file already says:
  - Basic Info gets `Design level` (suggested as `/sam:init` would: `docs/standards/design-system.md`) and `Browser test`.
  - Requirements Covered lists the features, rules and NFRs that the file's own tables name, with Tested by `—` and Status ⏳.
  - The endpoints come from the 0.1 API files (section 3).
  - Tests, Build Record and Bugs start empty. Only a mockup from 0.1 puts something in the Build Record (below).
- **Status:** every screen becomes 📝 Spec written (a ⏸️ Later mark stays). Its spec is approved with its module, on the first `/sam:build`. A screen with a sam 0.1 mockup in its Build Record is the exception: it waits for `/sam:mockup-screen` (the next bullet).
- **Screens built as mockups** in 0.1 are kept, not built again. A mockup whose spec is approved (by an earlier 0.2 `/sam:build`) is connected to the real endpoints, by `/sam:build` at its module or by `/sam:mockup-screen`. A mockup whose spec isn't approved is treated as 🎨 Mockup ready: the user approves it by looking at it, with `/sam:mockup-screen`, which then connects it. Every 0.1 mockup's design notes go to the Layout section. Its notes, review and approval go to a part of the Build Record headed `### Mockup (sam 0.1)`, and stay there as history: `/sam:mockup-screen` adds its own `### Mockup` part later.
- `docs/screens/_index.md` gets the Design level column and the 0.2 status legend.
- Each spec gets a Change History row with the Reason `Move to sam 0.2`.

## 3. Endpoints

- Each endpoint in 0.1's API files (`docs/api/<module>.md`) moves to the one place it belongs: the spec of the only screen that uses it, or `docs/api/shared.md` when two or more screens use it, or none does (a token refresh, a feed for other apps).
- `docs/api/_index.md`, if there is one, stays, and says for each endpoint where it is written now.
- Each 0.1 API file stays, with a note at the top that it is kept until the specs of its screens are approved and must not be changed. Delete it then.

## 4. Everything else

- The other files that sam 0.1 wrote (domain, requirements, roles, workflows) need no change. Their `> Step` line keeps 0.1's step number until a 0.2 step changes the file and writes its own: 0.1's steps 0–4 are 0.2's step 1, and step 5 is step 2. The same goes for "Raised in" in `open-questions.md`.
- Nothing is deleted until the module's specs are approved.
- End with a short summary: what moved, what to check first, and the next command.
