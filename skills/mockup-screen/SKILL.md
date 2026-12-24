---
name: mockup-screen
description: "Part of step 3 of sam. For the screens you pick, first builds the real screen on dummy data, has a second agent check it, asks you to approve it together with its spec, then connects it to the real API in the same run. Use after /sam:db, as /sam:mockup-screen <SCREEN ID> [<SCREEN ID> …] [what to change] [answers such as Q-03: (b)]."
disable-model-invocation: true
argument-hint: "<SCREEN ID> [SCREEN ID …] [what to change] [answers such as Q-03: (b)]"
allowed-tools: Read(${CLAUDE_PLUGIN_ROOT}/**), Read(/${CLAUDE_PLUGIN_ROOT}/**)
model: sonnet
effort: high
---

# Step 3: Mockups first, for the screens you pick

Goal: for the screens the user picks, build the **real screen** in the project's frontend on **dummy data**, with nothing built on the server. The user looks, asks for changes and approves: that approves the screen's spec too. Then, in the same run, **connect** the screen to the real API. A screen is cheap to change while nothing on the server depends on it.

This skill points to sections of `/sam:build` instead of repeating them: read `${CLAUDE_PLUGIN_ROOT}/skills/build/SKILL.md` for them. "build §3" means its section 3. The templates it names (`templates/…`) are in `${CLAUDE_PLUGIN_ROOT}/skills/build/templates/`.

## Before you start

1. **Check first**, before reading anything else, so that a blocked run costs little: read `docs/project.md` and follow `rules.md` §5 items 1–3. This step needs step 2 (Database) ✅ Done: if it isn't, say "This step needs step 2 (Database) to be approved first. Run `/sam:db` to finish it." and stop.
   Then check the frontend (the Stack and Folders in `project.md`): it must get its data from the API through one API client. If its pages are made on the server (Razor, Django templates, Laravel Blade …), say "Mockups need a frontend that gets its data from the API. This project's pages are made on the server, so build its screens with `/sam:build`." and stop. A run that stops here writes nothing.
2. Read `${CLAUDE_PLUGIN_ROOT}/shared/rules.md` and `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md`, and follow them all the way through. sam's folder is `${CLAUDE_PLUGIN_ROOT}`: where a shared file says `<sam folder>`, use this path. Read the other shared files only when `rules.md` §11 says.
3. Read `docs/standards/` (all of it), `docs/screens/_index.md`, and `docs/database/_index.md`.
4. **Work out what to do** from the argument (`$ARGUMENTS`): one or more screen IDs, then optionally what to change and answers. Apply answers (`Q-03: (b)`) first (`answering-questions.md`). The change typed after them is for the screens it names, or for the one screen given; if you can't tell which, ask.
   - **No screen ID:** name the screens whose mockup isn't connected yet: the ones that wait for a look (🎨 Mockup ready, or 📝 Spec written with a sam 0.1 mockup), the ones whose mockup was started but not finished (📝 or ✅, with a `### Mockup` part that has no approval row), and the ✅ or 🔨 ones with a mockup that was approved. Give the form `/sam:mockup-screen <SCREEN ID> [<SCREEN ID> …] [what to change]`, and stop.
   - **Each screen named**, by its status (one whose mockup is connected counts as 🎉 Done here, whatever its status):

   | Status | What happens |
   |---|---|
   | 📋 Listed | Write its spec (§2 item 1), then its mockup |
   | 📝 Spec written | Check the spec against its sources, as build §1 does, then build the mockup, or go on with the one started |
   | 📝 Spec written, with a mockup from sam 0.1 in its Build Record | Check the spec against its sources, as build §1 does, and run `check_links.py`. Then treat it as 🎨 Mockup ready: check the mockup against today's spec, fix what differs or is missing (§2 items 2–7), check it (§3), then ask for approval (§4) |
   | 🎨 Mockup ready | Finish any ⏳ Open round (first take the old row out of the approval table, if it is still there). Then make each answer that changes what the screen shows, does or sends, each typed change, and each spec change the mockup doesn't have yet, as a round (§4). If its Mockup part has no Review line, run §3. Then ask for approval (§4) |
   | ✅ Spec approved, with no mockup approved yet | Build the mockup, or go on with the one started. Approving it then covers its look, and any change to the spec |
   | ✅ Spec approved or 🔨 Building, with a mockup that was approved (a row in its approval table, or a mockup from sam 0.1), not connected yet | If there is an answer that changes what the screen shows, does or sends, a typed change, an ⏳ Open round, or a spec change the mockup doesn't have yet: make it as a round, and ask again (§4). Otherwise connect it (§5): don't build it or ask again |
   | 🔨 Building, with no mockup that was approved | `/sam:build` is building it: say so, and skip it |
   | 🎉 Done or ✏️ Spec changed | Already built: say so, and skip it. To change it: edit its spec and set it ✏️ Spec changed, then run `/sam:build <SCREEN ID>`. If its status is ✅ or 🔨, say instead that `/sam:build <SCREEN ID>` finishes it |
   | ⏸️ Later | Skip it, and say why |
   | Not in the screen list | Say so, and stop: screens are added by `/sam:init` |

   `conventions.md` §5 says what counts as an approved mockup, as "not connected yet", and as a spec change the mockup doesn't have yet. So that this can be told, every mockup, round, approval and connection adds a `Mockup …` row to the spec's Change History (§2 item 7, §4, §5 item 8).

   For a screen without a finished mockup (📋, 📝, or ✅ with no mockup approved yet), an answer or a typed change isn't a round: put it into the spec first, then build or fix the mockup with it.
5. Set step 3 to 🔄 Working in `docs/project.md` if it is ⏳ Waiting.
6. Say: "⚙️ Mockups run on Sonnet with high effort: a screen from a clear spec. Connecting a screen to the API ends with the build reviewer on Opus."

**Save as you go** (`rules.md` §7). The "how far" record is each screen's status (screen list and spec) plus its spec's `### Mockup` part (in the Build Record, as in `templates/screen.md`). Add that part, with its Code line, before you write a mockup's code: `/sam:build` then knows that a mockup was started. Fill each line when its work is done, and set the status last. A run that stops continues from what is recorded and already in the code.

## 1. Mock Mode

Skip this when every screen named only connects (§5) or is skipped, except the normal build check at its end, which §5 item 6 needs. **Mock Mode** is a development mode where dummy answers replace the server. In any stack it must have:

1. **One switch, in the one API client.** On (a development mode, such as Vite's `--mode mock`): dummy answers replace the server. Off: nothing changes. **The normal build never contains the dummy data** or Mock Mode. A new switch never goes in an `.env*` file (`rules.md` §6).
2. **Answers by endpoint** (`METHOD /path`, with its path parameters), with the API's own response shape and status codes (`api-rules.md`), made from the examples in the spec's section 10 and in `docs/api/shared.md`.
3. **States to pick from:** a small panel, shown only in Mock Mode, with each state, each error and each role. Each role has a sample person who is already logged in. For a screen that `Anyone` can open, "not logged in" is one of the choices.
4. **A short delay** before each answer, so that the loading state can be seen.
5. **Screenshots:** the project's screenshot script if it has one; otherwise the browser tool named in the Test tools of `docs/project.md`, such as Playwright.

The project **has** Mock Mode when the "Sample data" row of `docs/standards/code-rules.md` names a folder (in StudentSync: `src/mocks/`, run with `npm run dev:mock`), and the API client has the switch. Add each screen's answers and states there.

Otherwise (no row, the row still says "(only for `/sam:mockup-screen`: decided on the first mockup)", or there is no switch yet), set Mock Mode up now:

- If `code-rules.md` still says "(decide in the first `/sam:build`)" for the frontend's common code, do that first, as build §3 says, but **only its frontend half**: UI components, layout, the API client, constants, routes (and the helpers and types they need), the brand and layout in `design-system.md`, and the browser tool for the screenshots. The backend half waits for the first connection.
- Propose the Mock Mode folder and the switch (reuse what the frontend already has), and ask once (AskUserQuestion, header `Mock Mode`): **Set it up** / **I'll set it up myself**. If build §3's questions about folders, brand and layout are still open, ask them in the same call (at most 4 questions).
- On **Set it up**: build what is still missing of the 5 points above in the agreed folder, and keep what is already there. Then write the folder into the "Sample data" row of `code-rules.md` (add the row if it is missing): this answer confirms it. Last, do the normal build check.
- On **I'll set it up myself**: write the folder into that row, list the 5 points, say to run the command again when it is there, and stop.

**The normal build check** (after **Set it up**, and once in every run that connects a screen, §5 item 6): run the frontend's normal build, such as `npm run build`, and search what it made for two strings that only the dummy data holds, such as a sample person's email. If one is there, change how Mock Mode is loaded, so that the normal build leaves it out, and check again. A frontend with no build step doesn't need this check.

## 2. Each mockup

1. **The spec**, if it has none: write it as build §1 says (template, a Source for everything, questions instead of guesses, shared endpoints in `shared.md`, a layout sketch for showcase screens, `check_links.py`). Each endpoint's examples hold the data the mockup will show.
2. **The screen**, as build §4 item 3 says for building a screen: UI kit, design level, messages and fixed values from the constants, and nothing the spec doesn't say. All its data goes through the API client: no dummy data inside the screen. Give it its route, and its place in each role's menu where the screen list's Menus name it.
3. **Dummy data:** an answer for every endpoint the screen calls (its own and the shared ones), with realistic values in the project's locale (such as ₹, +91, DD-Mon-YYYY) and a fixed "today", for every role that can open it, and an answer for each error in the endpoints' tables.
4. **Nothing on the server:** no database change, no endpoint, no API test.
5. **States:** every state the design level needs (`design-system.md`), plus each error message of its endpoints and each role.
6. **Screenshots** of those states on desktop and mobile, whatever the screen's design level (basic screens too), in the screen's `desktop/` and `mobile/` folders (same file names in both). Take them from the frontend you started in Mock Mode, never from one that already runs (`rules.md` §6), and stop it afterwards. Look at them, and fix what differs from the spec and `design-system.md`, up to 2 rounds.
7. **Record it** in `### Mockup`: how to open it (command and address), the code folder, and the states with links to their screenshots. For a mockup from sam 0.1, start from what its old part says. Add the Change History row `Mockup built | Step 3` (from sam 0.1: `Mockup checked against the 0.2 spec | Step 3`). Last, set 🎨 Mockup ready in the spec and the screen list, and add 🎨 to the list's status legend if it isn't there.

## 3. The check by a second agent

One check per run, after all its mockups are built. Skip it when no mockup was built or changed in this run and every screen §4 will ask about already has a Review line. Start the agent `sam:mockup-reviewer` (`run_in_background: false`, no model or effort) with:

- the project folder and sam's folder
- the screen IDs, their spec files and `docs/api/shared.md`
- the list of files built or changed for the mockups: screen code, dummy data and Mock Mode files
- the screens' `desktop/` and `mobile/` folders, with the screenshots

Fix every ❌ Must fix (and take the screenshots again if the look changed). A ⚠️ becomes a question (`writing-questions.md`), listed in the spec's section 13. Write into each screen's Mockup part: "Review: <date>, <model>: N problems found, N fixed".

## 4. Approval

Skip screens with an approved mockup. For a 🎨 screen that was approved just before its run stopped, only finish item 6.

1. **Summary**, at most 8 lines (`rules.md` §9 item 2): how to open the mockup (the command, such as `npm run dev:mock`, and the address; if its port is taken now, the command and address for a free one), what to check first, the 🔴 questions, the files. For a mockup from sam 0.1, say that approving it now also approves its spec and what changed since.
2. **One AskUserQuestion**, with one question per screen (at most 4 screens per round; more screens, more rounds), header = the screen ID: "Approve the mockup of <SCREEN ID> <name>, with its spec? Approving means the screen looks and works as you want; sam then connects it to the real API." Options: **Approve** · **Change something** · **Not yet**. The description of **Change something**: "Type the change under Other, and sam makes it now and asks again."
   When the answers differ, take the approved screens first (items 3 and 6, without connecting them yet), then the changes (item 4), and ask again for the changed screens. Connect the approved ones together (§5) as soon as no question is left to ask: a screen left at **Not yet**, or at **Change something** with nothing typed, never holds them back.
3. **A team:** if `project.md` names people who also approve, ask (header `Team`) whether they have all seen and approved the mockups answered **Approve** (`rules.md` §9 item 4). If not, those screens stay 🎨 Mockup ready, with no approval row: the next run asks again.
4. **Change something** is a **round**. The change comes from Other, from the command, or from an answer (`Q-03`). If the user picked **Change something** without typing it, don't ask for it in plain text: the reply would run on the session's model (`rules.md` §8). Leave the screen 🎨 Mockup ready, and say: "Type `/sam:mockup-screen <SCREEN ID> <what to change>`."
   A round starts with a round row for each change (⏳ Open; ✅ Done when made), so that a run that stops loses none. Then set 🎨 Mockup ready, and take the screen's row out of the approval table, if it has one (its Change History row stays): the user looks again. Sort each change, and change the **spec first**, then the mockup:

   | Kind | What changes |
   |---|---|
   | Look only | The screen, and the layout sketch of a showcase screen. A new design level also goes into section 1 of the spec and the screen list |
   | What the screen does (fields, buttons, messages, roles) | The spec's sections 3–9, then the screen and the dummy data. For roles also "Who can open" in section 1, "Who can call" in section 10, and the screen list (its row and Menus); if `roles.md` says otherwise, ask first |
   | Endpoint | Its block in the spec or in `shared.md` (name the other screens that use it), then the dummy data. If it is already built and built screens use it: adding (a new field in the answer, a new optional input) is fine. Changing or removing what is there is asked first (AskUserQuestion, header `Endpoint`), naming those screens: **Change it, and update those screens** / **Keep it, and change the mockup instead** |
   | Database | The spec, then the screen and the dummy data. A new column or table is fine. Changing one that exists is asked first (`rules.md` §6). The database itself changes when connecting (§5) |

   A changed endpoint reaches other screens too:
   - **Built screens that use it** (after **Change it**): set them ✏️ Spec changed now, with a Change History row that names the endpoint. Connecting updates them (§5 item 2), or `/sam:build` if it runs first. If a later round takes the change back, set the ones that weren't updated yet 🎉 Done again, unless their spec has another change that isn't built yet: leave those ✏️.
   - **Other finished mockups that aren't connected yet** (🎨, ✅ or 🔨), and show or send what changed: each gets its own round now. A 📝 one only gets the Change History row (`conventions.md` §5): its spec is checked first.

   Then run `check_links.py`, take the screenshots again, and add the Change History row `Mockup round <N>: <what changed>`, with the user's name or the question's ID as its Reason. Run §3 again when the round changed what the screen does, an endpoint or the database (the round stays ⏳ Open until that check is done); after a look-only round, check it yourself. Ask again.
5. **Not yet:** it stays 🎨 Mockup ready. Say: "Run `/sam:mockup-screen <SCREEN ID>` again when you've looked, or type what to change after it."
6. **Approve:** write the name and date in the Mockup part's approval table (name the team too, if any), and the Change History row `Mockup approved, with its spec, by <name> | Step 3`.
   - **Module Approvals:** when every screen of the module has an approved spec, counting this one (✅, 🔨 or 🎉; ⏸️ Later screens don't count), add the module's row (`conventions.md` §3), unless it is already there. Otherwise build adds it when it approves the rest.
   - A note from sam 0.1 in the spec or the screen list may call this mockup approved, or say that build finishes it: update it.
   - **Last**, set ✅ Spec approved in the spec and the screen list. Then connect it (§5), in the same run, with no new command; with more than one screen, once no question is left to ask (item 2).

## 5. Connecting it to the API

**When it can connect.** It needs both:

- **Login:** the login and roles module (the first module in build order, `conventions.md` §2) is 🎉 Done. A screen of that module doesn't wait for its whole module: if it needs a logged-in user, it waits only until the module's login screen is 🎉 Done (in a run that connects both, until the login screen's real check passed).
- **The backend common code.** If `code-rules.md` still has "(decide in the first `/sam:build`)" for the backend, build §3's backend half comes first (with the backend folder, the test setup and the test database).

Until login is done, leave the screen "✅ Spec approved, with an approved mockup, not connected yet", and say so in the summary: `/sam:build` connects it when it reaches the screen's module, or a later `/sam:mockup-screen` once login is done.

For the screens that can connect, in build order: items 1–6 for each screen, then item 7 once, item 8 for each screen, and item 9 once.

1. Set it 🔨 Building.
2. As build §4 says, from the spec: the database change (item 1), the endpoints (item 2) and the tests (item 4). This screen's own code doesn't change: it already calls the API client.
   - A table it reads that doesn't exist yet is added, and its tests make their own data in the test database.
   - An endpoint another screen already built is reused as it is.
   - If this screen's approved spec changed a built endpoint (§4), change it, and bring the built screens that use it in line in the same run: update them (`running-again.md` §4), and run their tests again. Set each 🎉 Done again, in its spec and the screen list, when its tests pass, it has no open 🔴 bug and, if its frontend code changed, the real check passed for it too (item 5). If its spec has another change that isn't built yet, do only the endpoint's part and leave it ✏️ Spec changed, with its old spec version: `/sam:build` does the rest. Record it in its spec: the Change History row `Updated: <endpoint>, for <SCREEN ID> | Step 3`, then the Build Record (the spec version, the files, the tests, the real check).
3. If the real endpoint and the dummy data ever differ, **the spec decides**, and the other one is brought in line with it.
4. Run its tests with all the earlier ones, and its browser test if its spec says `Browser test: Yes`.
5. **The real check:** open the screen with the real server. This is a check, not a new test kept in the suite (unless `Browser test: Yes`).
   - **Start** your own API on the test database, and your own frontend in its normal mode, with Mock Mode off, calling that API. An app that already runs may have real data behind it: if a port is taken, follow `rules.md` §6. Take the test database's address from the tests' setup file or script, and give it to the API on the command line, in the variable the API reads. Never open a secrets file for it (`rules.md` §6). Make a few sample records for each role with the tests' helpers or the seed script (never real data), and keep no new file.
   - **Look:** for each role that can open the screen, log in as its sample person, open the screen's normal view, and check that it shows its data with no error message. Open a screen that `Anyone` can open without logging in ("as Anyone"). Do the same for each screen brought in line (item 2) whose frontend code changed.
   - **Browser tool:** the one the project already has for the login module's browser test. If this is the first screen that needs one, add it, and say so.
   - **Fix** what fails (item 3 decides), up to 2 rounds, then run the tests again. Then stop the servers you started.
   - **Write** it in the Mockup part: "Real check: <date>, as <roles>: <result>". While it fails, the screen stays 🔨 Building: say why.
6. The dummy data stays in the Mock Mode folder, for screenshots and demos, out of the normal build, and keeps matching the spec. After the run's last screen, do the normal build check once (§1), and write "Normal build: <date>, no dummy data" in the Mockup part of each screen connected.
7. **Review**, once per run: start `sam:build-reviewer` (`run_in_background: false`, no model or effort) with the project folder, sam's folder, the module code(s), the spec files of the screens connected in this run (and of any brought in line because an endpoint changed: only these, not the whole module), `docs/api/shared.md`, and the files built or changed. Fix every ❌, run the tests again, and write "Review: <model>: N found, N fixed" in each Build Record. A ⚠️ that needs the client becomes a question.
8. Record it as build §4 item 6 says. When its tests pass, the real check passed, and it has no open 🔴 bug: add the Change History row `Mockup connected | Step 3`, then set it 🎉 Done. The module's "Done on" and step 3's ✅ Done follow build §5 item 3.
9. **Summary** (at most 8 lines): screens connected, brought in line and waiting, tests, real check, review, files, and the next command (`/sam:mockup-screen <SCREEN IDs>` for screens still waiting for a look, otherwise `/sam:build`).

A run that stops after **Approve** loses nothing: the next `/sam:mockup-screen` or `/sam:build` that reaches the screen goes on from there, without asking again.

## Running again

The status table in "Before you start" says what to do for each screen: never show a menu, never start a mockup over. Read `running-again.md` and `answering-questions.md` when `rules.md` §11 says. An answer that changes what a screen shows, does or sends, while its mockup isn't connected yet, is a round (§4) of its mockup; one that changes a built screen's spec makes it ✏️ Spec changed.
