---
name: build
description: Step 3 of sam. Writes one spec per screen of a module, asks for one approval, then builds each approved screen with its database changes, endpoints, code and tests, and ends with a review by a second agent. Also changes a built screen when its spec changed, fixes its bugs and sets its design level. Use after /sam:db, as /sam:build, /sam:build <MODULE>, /sam:build <SCREEN ID> or /sam:build <SCREEN ID or MODULE> <basic|standard|showcase>.
disable-model-invocation: true
argument-hint: "[MODULE | SCREEN ID] [basic | standard | showcase] [answers such as Q-03: (b)]"
model: sonnet
effort: high
---

# Step 3: Build

Goal: turn the screen list into working, tested screens, **one module at a time**, with each screen's spec as the one place that says what it must do. Specs first, one approval, then the code follows the specs.

## Before you start

1. **Check first**, before reading anything else, so that a blocked run costs little: read `docs/project.md` and follow `rules.md` §5 items 1–3. This step needs step 2 (Database) ✅ Done: if it isn't, say "This step needs step 2 (Database) to be approved first. Run `/sam:db` to finish it." and stop.
2. Read `${CLAUDE_PLUGIN_ROOT}/shared/rules.md` and `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md`, and follow them all the way through. sam's folder is `${CLAUDE_PLUGIN_ROOT}`: where a shared file says `<sam folder>`, use this path. Read the other shared files only when `rules.md` §11 says.
3. Read `docs/standards/` (all of it), `docs/screens/_index.md`, and `docs/database/_index.md`.
4. **Work out what to do** from the argument (`$ARGUMENTS`):

   | Argument | Target |
   |---|---|
   | none | The first module in build order (`conventions.md` §2) that isn't done: its Module Approvals row has no "Done on" |
   | a module code (`USR`) | That module |
   | a screen ID (`SCR-USR-01`) | That screen only |
   | a level after either (`showcase`) | First set that design level in the spec's Basic Info and the screen list (Change History: the user's name as Reason), then build |
   | answers (`Q-03: (b)`) | Apply them first (`answering-questions.md`) |

   A screen that is ⏸️ Later is skipped, and so is a module whose screens are all ⏸️ Later. With no argument, a module whose unfinished screens all wait for a mockup (the first row below) is passed over too, and the summary names those screens with `/sam:mockup-screen <screen ID>`.

   Screens with a mockup (`/sam:mockup-screen`):

   | Screen | What build does |
   |---|---|
   | 🎨 Mockup ready, or 📝 Spec written with a sam 0.1 mockup in its Build Record | It waits for `/sam:mockup-screen`: don't rewrite or approve its spec, and don't build it |
   | ✅ Spec approved or 🔨 Building, with an approved mockup, not connected yet | Connect it as `/sam:mockup-screen` §5 says (§4 item 3): don't build the screen or ask again |

   "Approved mockup" means the spec's `### Mockup` part has a row in its approval table. "Not connected yet" means it has no Real check.
5. Set step 3 to 🔄 Working in `docs/project.md` if it is ⏳ Waiting.
6. Tell the user: "⚙️ Build runs on Sonnet with high effort: writing code from clear specs. Its reviewer runs on Opus, once per module, because security, permissions and rules are where mistakes cost most."

**Save as you go** (`rules.md` §7). The "how far" record is each screen's status in the screen list and its spec's Build Record: a screen is 🔨 Building until its tests pass, then 🎉 Done. A run that stops continues at the first screen of the module that isn't 🎉 Done.

## 1. Specs → `docs/screens/<screen folder>/spec.md`

For every screen of the module that has no spec yet (📋 Listed), write one from `${CLAUDE_SKILL_DIR}/templates/screen.md`. Its sources: the screen's row and key fields in the screen list, the features in `modules.md`, the rules, `roles.md`, the workflows, the database tables and `docs/standards/`. Every field, button, rule and message has a Source (`rules.md` §4); what the sources don't say becomes a question (`writing-questions.md`), never a guess.

- **Endpoints:** an endpoint only this screen uses goes in its own section 10. One that two or more screens use goes in `docs/api/shared.md` (`${CLAUDE_SKILL_DIR}/templates/shared-endpoints.md`), written once, and each spec links to it. Before writing one, look in `shared.md` and in the module's other specs: never write the same endpoint twice.
- **Requirements Covered:** every feature on the screen and every rule and NFR it checks, with "Met by" (a field, a button, an endpoint and its error). Tested by `—` and Status ⏳ until it is built.
- **Showcase screens** also get a layout sketch in section 11.
- **Things that aren't screens** (messages, automatic jobs, documents) that belong to this module get a short spec of their own in `docs/screens/not-screens/<MODULE>-<name>.md` (`USR-verification-email.md`), with only the sections that apply.
- A spec that already exists (📝 Spec written) is only checked against its sources, not rewritten.
- Set each new spec 📝 Spec written in the spec and in the screen list.

Then run `check_links.py`, and fix what it lists.

## 2. Approval of the module's specs

If every spec of the module is already ✅ Spec approved, skip this. Screens waiting for a mockup don't count here, and are not part of this approval. Otherwise follow `rules.md` §9 for the specs (summary, team check, AskUserQuestion). Counts line: screens, endpoints (own and shared), questions by priority. On **Approve**, set the specs ✅ Spec approved; then go on, in the same run. Add the module's row to the screen list's Module Approvals table (`conventions.md` §3) only when every spec of the module is approved (✅, 🔨 or 🎉), none waiting for a mockup, and there is no row yet. Only approved specs are built.

## 3. Common code (the first build only)

If `docs/standards/code-rules.md` still says "(decide in the first `/sam:build`)":

`/sam:mockup-screen` may have set up the frontend half already (its rows then name folders): do only what is still marked so, the backend half.

1. Look at the project's folders (`docs/project.md`). If the backend or frontend folder doesn't exist yet, say what you will create, with the stack in `project.md`, and ask once (AskUserQuestion, header `Setup`): **Create it** / **I'll create it myself**.
2. Propose a folder for each kind of common code, following the stack's usual layout and what the project already has, and ask once (header `Folders`). Write the answer into `code-rules.md` ("Confirmed with the user") and the decided brand and layout into `design-system.md`.
3. Build the common pieces first: the API client, the response format, error handling, the permission check, the base for tables, the constants (statuses, roles, messages), and the test setup with its separate test database.

Packages: only what the stack and the specs need, newest versions the project's tools trust; say which you add.

## 4. Each screen, in the module's order

Set it 🔨 Building, then:

1. **Database.** A column or table the spec needs and the database lacks: add it with the stack's migration or model, update its file in `docs/database/tables/`, and tell the user. Changing or removing one that exists: ask first (`rules.md` §6).
2. **Endpoints**, exactly as the specs say: who can call (the permission check on the server, not only a hidden button), the rules checked, each error with its code and message, and what happens after success. Use `api-rules.md` and `naming-rules.md`.
3. **The screen**, in the project's frontend with its UI kit, at its design level (`design-system.md`). It shows the spec's fields, buttons, messages and role differences, and nothing else. Messages and fixed values come from the constants. A screen with an approved mockup isn't built again: it is connected as `/sam:mockup-screen` §5 says (its server side, its tests and the real check). For that screen, read `${CLAUDE_PLUGIN_ROOT}/skills/mockup-screen/SKILL.md` §5 and follow its items 1–6 and 8; this file's §5 review (item 2) and summary (item 4) stand in for its items 7 and 9.
4. **Tests** (`code-rules.md` §3): for each endpoint the success, each error and each role allowed or refused. Number them in section 12 (`T1` …) and tick each that passes. Run them with all earlier tests. A test that fails is fixed in the code, never by changing the test to fit, unless the test is wrong against the spec.
5. **Showcase screens:** take screenshots on desktop and mobile (normal, empty, error, and the states the spec names) into the screen's `desktop/` and `mobile/` folders, compare them with the layout sketch and `design-system.md`, and fix what differs, up to 2 rounds.
6. **Record it** in the spec: Requirements Covered (Tested by, Status ✅), the Build Record (built on, the spec version (the date of its last Change History row), the files, the tests passed, the screenshots), and a Change History row `Built | Step 3`. Set it 🎉 Done if its tests pass and it has no open 🔴 bug; otherwise leave it 🔨 Building and say why.

When the spec says something that can't be built as written (it contradicts another spec, a rule, or the database), stop and ask: change the spec first, then the code (`rules.md` §2, rule 4).

## 5. End of the module

1. Run the **browser tests** of the module (login, money, and specs that say `Browser test: Yes`).
2. **Review.** Start the agent `sam:build-reviewer` (`run_in_background: false`, no model or effort) with the project folder, sam's folder, the module code, its spec files and the list of files built. Fix every ❌ Must fix, run the tests again, and write "Review: <model>: N found, N fixed" in each spec's Build Record. A ⚠️ that needs the client becomes a question.
3. When every screen of the module is 🎉 Done, fill in "Done on" in Module Approvals. When every screen in the list is 🎉 Done (⏸️ Later ones don't count), set step 3 ✅ Done in `project.md`.
4. Summary (at most 8 lines, `rules.md` §9 item 2): screens done, tests passed, review result, files changed, the screens waiting for a mockup (each with `/sam:mockup-screen <screen ID>`), and the next command (`/sam:build` for the next module).

## Changing a screen later

Follow `running-again.md` §4: a changed spec (✏️ Spec changed) changes only what the change touches; a bug goes in the spec's Bugs table, is fixed, and the tests run again; a new design level reworks only the look; code changed by hand that disagrees with its spec makes build stop and ask.
