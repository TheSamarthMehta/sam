---
name: build
description: Step 3 of sam. Writes one spec per screen of a module, asks for one approval, then builds each approved screen with its database changes, endpoints, code and tests, and ends with a review by a second agent. Also changes a built screen when its spec changed, fixes its bugs and sets its design level. Use after /sam:db, as /sam:build, /sam:build <MODULE>, /sam:build <SCREEN ID> or /sam:build <SCREEN ID or MODULE> <basic|standard|showcase>.
disable-model-invocation: true
argument-hint: "[MODULE | SCREEN ID] [basic | standard | showcase] [answers such as Q-03: (b)]"
allowed-tools: Read(${CLAUDE_PLUGIN_ROOT}/**), Read(/${CLAUDE_PLUGIN_ROOT}/**)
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

   A screen that is ⏸️ Later is skipped, and so is a module whose screens are all ⏸️ Later. With no argument, a module whose unfinished screens all wait for a mockup (the first three rows below) is passed over too, and the summary names those screens with `/sam:mockup-screen <screen ID>`. The first module in build order (login and roles) is never passed over, because every other module needs it: if its unfinished screens all wait, name them the same way, say why, and stop (such a run writes nothing except typed answers). `/sam:build <MODULE>` still builds another module on purpose: say so.

   A screen whose mockup is connected is like any other built one, whatever its status. Screens with a mockup that isn't connected yet (`/sam:mockup-screen`; `conventions.md` §5 says what counts as an approved mockup, and as connected):

   | Screen | What build does |
   |---|---|
   | 🎨 Mockup ready with no approval row, or 📝 Spec written with a sam 0.1 mockup in its Build Record | It waits for `/sam:mockup-screen`: don't rewrite or approve its spec, and don't build it |
   | 📝 Spec written or ✅ Spec approved, with a `### Mockup` part that has no approval row (a mockup was started) | It waits in the same way |
   | 📝 Spec written, 🎨 Mockup ready, ✅ Spec approved or 🔨 Building, with an ⏳ Open round or with a spec change its mockup doesn't have yet (`conventions.md` §5) | It waits in the same way, also when its mockup was approved |
   | ✅ Spec approved or 🔨 Building, with an approved mockup, not connected yet (or 🎨 Mockup ready with an approval row: finish its approval first) | Connect it as `/sam:mockup-screen` §5 says (§4 item 3): don't build the screen or ask again. If it can't connect yet (§5, "When it can connect"), leave it as it is, and name it in the summary |

   The user approves a mockup's look by looking. So don't set a new design level here for a screen whose mockup isn't connected yet: say `/sam:mockup-screen <screen ID> <level>`.
5. Set step 3 to 🔄 Working in `docs/project.md` if it is ⏳ Waiting.
6. Tell the user: "⚙️ Build runs on Sonnet with high effort: writing code from clear specs. Its reviewer runs on Opus, once per module, because security, permissions and rules are where mistakes cost most."

**Save as you go** (`rules.md` §7). The "how far" record is each screen's status in the screen list and its spec's Build Record: a screen is 🔨 Building until its tests pass (for a mockup being connected, its real check too), then 🎉 Done. A run that stops continues at the first screen of the module that isn't 🎉 Done (screens waiting for a mockup, and ⏸️ Later ones, don't count).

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

If every spec of the module is already approved (✅, 🔨 or 🎉), don't ask. Screens waiting for a mockup don't count here, and are not part of this approval. Otherwise follow `rules.md` §9 for the specs (summary, team check, AskUserQuestion). Counts line: screens, endpoints (own and shared), questions by priority. On **Approve**, set the specs ✅ Spec approved; then go on, in the same run. Only approved specs are built.

Whether you asked or not: when every screen of the module has an approved spec (✅, 🔨 or 🎉; ⏸️ Later screens don't count), add the module's row to the screen list's Module Approvals table (`conventions.md` §3), unless it is already there.

## 3. Common code (the first build only)

Do this if `docs/standards/code-rules.md` still says "(decide in the first `/sam:build`)", and only for the rows that say so: `/sam:mockup-screen` may have set up the frontend half already. Leave the "Sample data" row alone: the first mockup decides it.

1. Look at the project's folders (`docs/project.md`). If the backend or frontend folder doesn't exist yet, say what you will create, with the stack in `project.md`, and ask once (AskUserQuestion, header `Setup`): **Create it** / **I'll create it myself**.
2. Propose a folder for each kind of common code, following the stack's usual layout and what the project already has, and ask once (header `Folders`). In the same call, ask for what `design-system.md` still leaves open: the colours, fonts and logo (header `Brand`) and the layout (header `Layout`). Write the answers into `code-rules.md` ("Confirmed with the user") and `design-system.md`.
3. Build the common pieces first: the API client, the response format, error handling, the permission check, the base for tables, the constants (statuses, roles, messages), and the test setup with its separate test database.

Packages: only what the stack and the specs need, newest versions the project's tools trust; say which you add.

## 4. Each screen, in the module's order

Set it 🔨 Building, then:

1. **Database.** A column or table the spec needs and the database lacks: add it with the stack's migration or model, update its file in `docs/database/tables/`, and tell the user. Changing or removing one that exists: ask first (`rules.md` §6).
2. **Endpoints**, exactly as the specs say: who can call (the permission check on the server, not only a hidden button), the rules checked, each error with its code and message, and what happens after success. Use `api-rules.md` and `naming-rules.md`.
3. **The screen**, in the project's frontend with its UI kit, at its design level (`design-system.md`). It shows the spec's fields, buttons, messages and role differences, and nothing else. Messages and fixed values come from the constants.

   **A screen with an approved mockup, not connected yet,** isn't built again: connect it as `/sam:mockup-screen` §5 says. Read `${CLAUDE_PLUGIN_ROOT}/skills/mockup-screen/SKILL.md` §5 and the normal build check in its §1 (the "§" numbers in that file mean its own sections). Check its "When it can connect", and follow its items 1–6 and 8 in place of items 1, 2 and 4 here. Skip the showcase screenshots (item 5 here): the mockup's stay. Record it once, as item 6 here says. Only when its real check passed too, add the row `Mockup connected` (that file's item 8), and set 🎉 Done. This file's §5 review (item 2) and summary (item 4) stand in for its items 7 and 9.
4. **Tests** (`code-rules.md` §3): for each endpoint the success, each error and each role allowed or refused. Number them in section 12 (`T1` …) and tick each that passes. Run them with all earlier tests. A test that fails is fixed in the code, never by changing the test to fit, unless the test is wrong against the spec.
5. **Showcase screens:** take screenshots on desktop and mobile (normal, empty, error, and the states the spec names) into the screen's `desktop/` and `mobile/` folders, compare them with the layout sketch and `design-system.md`, and fix what differs, up to 2 rounds.
6. **Record it** in the spec: Requirements Covered (Tested by, Status ✅), the Build Record (built on, the spec version (the date of its last Change History row), the files, the tests passed, the screenshots), and a Change History row `Built | Step 3`. Set it 🎉 Done if its tests pass and it has no open 🔴 bug; otherwise leave it 🔨 Building and say why.

When the spec says something that can't be built as written (it contradicts another spec, a rule, or the database), stop and ask: change the spec first, then the code (`rules.md` §2, rule 4).

## 5. End of the module

If this run built, changed and connected nothing, and every 🎉 Done screen of the module already has a Review in its Build Record (the Review line of its `### Mockup` part doesn't count), skip items 1 and 2.

1. Run the **browser tests** of the module (login, money, and specs that say `Browser test: Yes`).
2. **Review.** Start the agent `sam:build-reviewer` (`run_in_background: false`, no model or effort) with the project folder, sam's folder, the module code, the spec files of its screens that are 🔨 Building or 🎉 Done (never one that waits for a mockup or can't connect yet: its endpoints would look missing), of its things that aren't screens (`docs/screens/not-screens/`), and of other modules' screens brought in line because an endpoint changed, `docs/api/shared.md`, and the list of files built or changed. Fix every ❌ Must fix, run the tests again, and write "Review: <model>: N found, N fixed" in each spec's Build Record. A ⚠️ that needs the client becomes a question.
3. When every screen of the module is 🎉 Done, fill in "Done on" in Module Approvals (add the module's row first, if it isn't there yet). When every screen in the list is 🎉 Done (⏸️ Later ones don't count), set step 3 ✅ Done in `project.md`.
4. Summary (at most 8 lines, `rules.md` §9 item 2): screens done, tests passed, review result, files changed, the screens waiting for a mockup (each with `/sam:mockup-screen <screen ID>`), the approved mockups that can't connect yet, the screens of finished modules that aren't 🎉 Done (⏸️ Later ones don't count; each with `/sam:build <screen ID>`), and the next command (`/sam:build` for the next module).

## Changing a screen later

Follow `running-again.md` §4: a changed spec (✏️ Spec changed) changes only what the change touches; a bug goes in the spec's Bugs table, is fixed, and the tests run again; a new design level reworks only the look; code changed by hand that disagrees with its spec makes build stop and ask.
