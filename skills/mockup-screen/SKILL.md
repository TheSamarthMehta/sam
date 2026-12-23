---
name: mockup-screen
description: Part of step 3 of sam. For the screens you pick, first builds the real screen on dummy data, has a second agent check it, asks you to approve it together with its spec, then connects it to the real API in the same run. Use after /sam:db, as /sam:mockup-screen <SCREEN ID> [<SCREEN ID> …] [what to change] [answers such as Q-03: (b)].
disable-model-invocation: true
argument-hint: "<SCREEN ID> [SCREEN ID …] [what to change] [answers such as Q-03: (b)]"
model: sonnet
effort: high
---

# Step 3: Mockups first, for the screens you pick

Goal: for the screens the user picks, build the **real screen** in the project's frontend on **dummy data**, with nothing built on the server. The user looks, asks for changes and approves: that approves the screen's spec too. Then, in the same run, **connect** the screen to the real API. A screen is cheap to change while nothing on the server depends on it.

This skill points to sections of `/sam:build` instead of repeating them: read `${CLAUDE_PLUGIN_ROOT}/skills/build/SKILL.md` for them. "build §3" means its section 3.

## Before you start

1. **Check first**, before reading anything else, so that a blocked run costs little: read `docs/project.md` and follow `rules.md` §5 items 1–3. This step needs step 2 (Database) ✅ Done: if it isn't, say "This step needs step 2 (Database) to be approved first. Run `/sam:db` to finish it." and stop.
   Then check the frontend (the Stack and Folders in `project.md`): it must get its data from the API through one API client. If its pages are made on the server (Razor, Django templates, Laravel Blade …), say "Mockups need a frontend that gets its data from the API. This project's pages are made on the server, so build its screens with `/sam:build`." and stop. A run that stops here writes nothing.
2. Read `${CLAUDE_PLUGIN_ROOT}/shared/rules.md` and `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md`, and follow them all the way through. sam's folder is `${CLAUDE_PLUGIN_ROOT}`: where a shared file says `<sam folder>`, use this path. Read the other shared files only when `rules.md` §11 says.
3. Read `docs/standards/` (all of it), `docs/screens/_index.md`, and `docs/database/_index.md`.
4. **Work out what to do** from the argument (`$ARGUMENTS`): one or more screen IDs, then optionally what to change and answers. Apply answers (`Q-03: (b)`) first (`answering-questions.md`). The change typed after them is for the screens it names, or for the one screen given; if you can't tell which, ask.
   - **No screen ID:** name the screens that wait for a look (🎨 Mockup ready, or a 📝 screen with a sam 0.1 mockup) and those with an approved mockup that wait for connecting, give the form `/sam:mockup-screen <SCREEN ID> [<SCREEN ID> …] [what to change]`, and stop.
   - **Each screen named**, by its status:

   | Status | What happens |
   |---|---|
   | 📋 Listed | Write its spec (§2 item 1), then its mockup |
   | 📝 Spec written | Check the spec against its sources, as build §1 does, then build the mockup |
   | 📝 Spec written, with a mockup from sam 0.1 in its Build Record | Treat it as 🎨 Mockup ready: check the mockup against today's spec, fix what differs or is missing (§2 items 2–7), check it (§3), then ask for approval (§4) |
   | 🎨 Mockup ready | Go on: apply answers or the typed change (a round, §4). If the spec has a Change History row later than the mockup's, bring the mockup in line. If its Mockup part has no Review line, run §3. Then ask for approval |
   | ✅ Spec approved, not built, no mockup | Build the mockup. Approving it then covers its look, and any change to the spec |
   | ✅ Spec approved, with an approved mockup, not connected yet | Connect it (§5): don't build it or ask again |
   | 🔨 Building | If its Mockup part shows an approved mockup, go on connecting it (§5). Otherwise `/sam:build` is building it: say so, and skip it |
   | 🎉 Done or ✏️ Spec changed | Already built: say so, and skip it. To change it: edit its spec, then run `/sam:build <SCREEN ID>` |
   | ⏸️ Later | Skip it, and say why |
   | Not in the screen list | Say so, and stop: screens are added by `/sam:init` |

   "Approved mockup" means the Mockup part's approval table has a row. "Not connected yet" means it has no Real check.
5. Set step 3 to 🔄 Working in `docs/project.md` if it is ⏳ Waiting.
6. Say: "⚙️ Mockups run on Sonnet with high effort: a screen from a clear spec. Connecting a screen to the API ends with the build reviewer on Opus."

**Save as you go** (`rules.md` §7). The "how far" record is each screen's status (screen list and spec) plus its spec's `### Mockup` part (in the Build Record, as in `${CLAUDE_PLUGIN_ROOT}/skills/build/templates/screen.md`; add it if the spec has none). Fill each line when its work is done, and set the status last. A run that stops continues from what is recorded and already in the code.

## 1. Mock Mode

Skip this when no screen needs a mockup built or changed. **Mock Mode** is a development mode where dummy answers replace the server. In any stack it must have:

1. **One switch, in the one API client.** On (a development mode, such as Vite's `--mode mock`): dummy answers replace the server. Off: nothing changes. **The normal build never contains the dummy data** or Mock Mode.
2. **Answers by endpoint** (`METHOD /path`, with its path parameters), with the API's own response shape and status codes (`api-rules.md`), made from the examples in the spec's section 10 and in `docs/api/shared.md`.
3. **States to pick from:** a small panel, shown only in Mock Mode, with each state, each error and each role. Each role has a sample person who is already logged in.
4. **A short delay** before each answer, so that the loading state can be seen.
5. **Screenshots:** the project's screenshot script if it has one; otherwise Playwright, from the test tools.

The project **has** Mock Mode when the "Sample data" row of `docs/standards/code-rules.md` names a folder (in StudentSync: `src/mocks/`, run with `npm run dev:mock`), and the API client has the switch. Add each screen's answers and states there.

Otherwise (no row, the row still says "(only for `/sam:mockup-screen`: decided on the first mockup)", or there is no switch yet), set Mock Mode up now:

- If `code-rules.md` still says "(decide in the first `/sam:build`)" for the frontend's common code, do that first, as build §3 says, but **only its frontend half**: UI components, layout, the API client, constants, routes (and the helpers and types they need). The backend half waits for the first connection.
- Propose the Mock Mode folder and the switch (reuse what the frontend already has), and ask once (AskUserQuestion, header `Mock Mode`): **Set it up** / **I'll set it up myself**.
- On **Set it up**: build the 5 points above in the agreed folder. Then, last, write the folder into the "Sample data" row of `code-rules.md` (add the row if it is missing), confirmed with the user.
- On **I'll set it up myself**: write the folder into that row, list the 5 points, say to run the command again when it is there, and stop.

## 2. Each mockup

1. **The spec**, if it has none: write it as build §1 says (template, a Source for everything, questions instead of guesses, shared endpoints in `shared.md`, a layout sketch for showcase screens, `check_links.py`). Each endpoint's examples hold the data the mockup will show.
2. **The screen**, as build §4 item 3 says: UI kit, design level, messages and fixed values from the constants, and nothing the spec doesn't say. All its data goes through the API client: no dummy data inside the screen. Give it its route and its place in each role's menu.
3. **Dummy data:** an answer for every endpoint the screen calls (its own and the shared ones), with realistic values in the project's locale (such as ₹, +91, DD-Mon-YYYY) and a fixed "today", for every role that can open it, and an answer for each error in the endpoints' tables.
4. **Nothing on the server:** no database change, no endpoint, no API test.
5. **States:** every state the design level needs (`design-system.md`), plus each error message of its endpoints and each role.
6. **Screenshots** of those states on desktop and mobile, at every design level, in the screen's `desktop/` and `mobile/` folders (same file names in both). Look at them, and fix what differs from the spec and `design-system.md`, up to 2 rounds.
7. **Record it** in `### Mockup`: how to open it (command and address), the code folder, and the states with links to their screenshots. Set 🎨 Mockup ready in the spec and the screen list, and add a Change History row `Mockup built | Step 3`.

## 3. The check by a second agent

One check per run, after all its mockups are built. Start the agent `sam:mockup-reviewer` (`run_in_background: false`, no model or effort) with:

- the project folder and sam's folder
- the screen IDs, their spec files and `docs/api/shared.md`
- the list of files built or changed for the mockups: screen code, dummy data and Mock Mode files
- the screens' `desktop/` and `mobile/` folders, with the screenshots

Fix every ❌ Must fix (and take the screenshots again if the look changed). A ⚠️ becomes a question (`writing-questions.md`), listed in the spec's section 13. Write into each screen's Mockup part: "Review: <date>, <model>: N problems found, N fixed".

## 4. Approval

Skip screens whose mockup is already approved.

1. **Summary**, at most 8 lines (`rules.md` §9 item 2): how to open the mockup (the command, such as `npm run dev:mock`, and the address), what to check first, the 🔴 questions, the files.
2. **One AskUserQuestion**, with one question per screen (at most 4 screens per round; more screens, more rounds), header = the screen ID: "Approve the mockup of <SCREEN ID> <name>, with its spec? Approving means the screen looks and works as you want; sam then connects it to the real API." Options: **Approve** · **Change something** · **Not yet**.
3. **A team:** if `project.md` names people who also approve, ask (header `Team`) whether they have all seen and approved it (`rules.md` §9 item 4). If not, leave it 🎨 Mockup ready and stop: the next run asks again.
4. **Change something:** ask what (plain text, unless already typed). Add a round row for each change (⏳ Open; ✅ Done when made). Sort it, and change the **spec first**, then the mockup:

   | Kind | What changes |
   |---|---|
   | Look only | The screen, and the layout sketch of a showcase screen |
   | What the screen does (fields, buttons, messages, roles) | The spec's sections 4–9, then the screen and the dummy data |
   | Endpoint | Its block in the spec or in `shared.md` (name the other screens that use it), then the dummy data. If it is already built and built screens use it: adding (a new field in the answer, a new optional input) is fine. Changing or removing what is there is asked first (AskUserQuestion, header `Endpoint`), naming those screens: **Change it, and update those screens** / **Keep it, and change the mockup instead** |
   | Database | The spec, then the screen and the dummy data. A new column or table is fine. Changing one that exists is asked first (`rules.md` §6). The database itself changes when connecting (§5) |

   Then take the screenshots again. Run §3 again only when the round changed what the screen does or an endpoint; after a look-only round, check it yourself. Ask again.
5. **Not yet:** it stays 🎨 Mockup ready. Say: "Run `/sam:mockup-screen <SCREEN ID>` again when you've looked, or type what to change after it."
6. **Approve:** write the name and date in the Mockup part's approval table (name the team too, if any) and a Change History row, then set ✅ Spec approved in the spec and the screen list. If every spec of its module is now approved, add the module's row to Module Approvals (`conventions.md` §3); otherwise build adds it when it approves the rest. Then connect it (§5), in the same run, with no new command.

## 5. Connecting it to the API

**When it can connect.** It needs the login and roles module (the first module in build order, `conventions.md` §2) 🎉 Done, unless the screen belongs to that module, and the backend common code. If the login module isn't done, leave the screen "✅ Spec approved, with an approved mockup, not connected yet", and say so in the summary: `/sam:build` connects it when it reaches the screen's module, or a later `/sam:mockup-screen` once login is done. If `code-rules.md` still has "(decide in the first `/sam:build`)" for the backend, build §3's backend half comes first (with the backend folder and the test database).

For the screens that can connect, in build order:

1. Set it 🔨 Building.
2. As build §4 says, from the spec: the database change (item 1), the endpoints (item 2) and the tests (item 4). A table it reads that doesn't exist yet is added, and its tests make their own data in the test database. An endpoint another screen already built is reused as it is. If this screen's approved spec changed it (§4), change it, and bring the built screens that use it in line in the same run: their specs become ✏️ Spec changed and are updated (`running-again.md` §4), and their tests run again. This screen's own code doesn't change: it already calls the API client.
3. If the real endpoint and the dummy data ever differ, **the spec decides**, and the other one is brought in line with it.
4. Run its tests with all the earlier ones, and its browser test if its spec says `Browser test: Yes`.
5. **The real check.** Start the API on the test database, with a few sample records for each role (never real data), and the frontend in its normal mode, with Mock Mode off. For each role that can open the screen, log in as its sample person, open the screen's normal view, and check that it shows its data with no error message. Fix what fails (item 3 decides), up to 2 rounds, then run the tests again. Use the browser tool the project already has for the login module's browser test. This is a check, not a new test kept in the suite (unless `Browser test: Yes`). Write it in the Mockup part: "Real check: <date>, as <roles>: <result>". While it fails, the screen stays 🔨 Building: say why.
6. The dummy data stays in the Mock Mode folder, for screenshots and demos, out of the normal build, and keeps matching the spec.
7. **Review**, once per run: start `sam:build-reviewer` (`run_in_background: false`, no model or effort) with the project folder, sam's folder, the module code(s), the spec files of the screens connected in this run (and of any brought in line because an endpoint changed: only these, not the whole module), `docs/api/shared.md`, and the files built or changed. Fix every ❌, run the tests again, and write "Review: <model>: N found, N fixed" in each Build Record. A ⚠️ that needs the client becomes a question.
8. Record it as build §4 item 6 says. Set 🎉 Done when its tests pass, the real check passed, and it has no open 🔴 bug. The module's "Done on" and step 3's ✅ Done follow build §5 item 3.
9. **Summary** (at most 8 lines): screens connected and waiting, tests, real check, review, files, and the next command (`/sam:mockup-screen <SCREEN IDs>` for screens still waiting for a look, otherwise `/sam:build`).

A run that stops after the approval loses nothing: the next `/sam:mockup-screen` or `/sam:build` sees "✅ Spec approved, with an approved mockup, not connected yet" and connects it.

## Running again

The status table in "Before you start" says what to do for each screen: never show a menu, never start a mockup over. Read `running-again.md` and `answering-questions.md` when `rules.md` §11 says. An answer that changes the spec of a 🎨 screen is a round (§4) of its mockup; one that changes a built screen's spec makes it ✏️ Spec changed.
