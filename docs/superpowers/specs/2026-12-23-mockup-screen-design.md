# `/sam:mockup-screen`: design

> Written 23-Dec-2026 · Approved by the user on 23-Dec-2026 · Planned for sam 0.2.0-alpha.4

## 1. What and why

For the screens the user picks, sam first builds the **real screen** in the project's frontend, running on **dummy data**, with nothing built on the server. The user looks at it, asks for changes, and approves. Approving the mockup also approves the screen's spec. Then, in the same run, sam **connects** the screen to the real API: the database changes, the endpoints, the tests and the review, as `/sam:build` does. The screen is then 🎉 Done.

**Why:** a screen is cheap to change while nothing on the server depends on it. For the screens that matter most (dashboards, the main flow, anything a client must see first), the user wants to settle how the screen looks and works before sam spends work on endpoints and tests. Every other screen is built by `/sam:build`, as today.

**Who uses it:** the developer running sam on a project (on StudentSync, the user), and the people that `docs/project.md` names as approvers.

## 2. Goals, non-goals, anti-goals

**Goals**
- Opt-in, per screen: `/sam:mockup-screen SCR-TSK-01`, with one or more screen IDs.
- The mockup is the screen itself, not a throwaway: the same code, UI kit and design level. Only the data comes from somewhere else.
- The dummy data has exactly the shape of the spec's endpoint examples, so connecting the screen needs no change to it.
- Every state that the design level needs, each error of its endpoints, and each role can be seen; screenshots on desktop and mobile.
- One approval per screen: the spec and the mockup together.
- On approval, the same run connects the screen and finishes it.
- Works on any stack, and reuses a project's Mock Mode when it already has one.
- Saves as it goes: a run cut off by a usage limit continues where it stopped.

**Non-goals**
- Mockups of things that aren't screens (emails, automatic jobs, documents).
- A whole module in one command: the user names the screens.
- Mockups before the database is approved: a spec's fields point to database columns, and connecting needs the database.
- Projects whose pages are made on the server (such as Razor, Django templates or Laravel Blade): they have no frontend API client to switch, so the command says so and points to `/sam:build` (5.2).
- An online preview link (declined on 10-Dec-2026), design tools, or claude.ai artifacts (rejected on 10-Dec-2026).
- A new `/sam:status`: it stays 0.1's until 0.2.0 (PLAN.md §10, Phase 4), so it won't show the new status yet.

**Anti-goals.** It has failed, even if it runs, when:
- connecting means rewriting the screen, because the dummy data didn't match the endpoints;
- the mockup shows more or less than its spec;
- `/sam:build` builds over a mockup that is waiting for approval;
- dummy data ends up in the normal build;
- the user is stopped more than once per screen in a round;
- UI work runs on Opus.

## 3. Decided with the user

| Decision | When |
|---|---|
| The mockup comes first and is approved together with its spec (option B: one stop) | 23-Dec-2026 |
| On approval, the same run connects the screen to the API ("if the user approved just bind it with API") | 22-Dec-2026 |
| Reuse the project's Mock Mode (StudentSync's, from 0.1), and the flow in section 5 | Proposed 22-Dec, accepted 23-Dec-2026 |
| Every piece is checked by a second agent and tested, sam is made ready for other developers, and the user gets a list of what changed | 22-Dec-2026 |
| Before a connected screen is 🎉 Done, sam opens it once with the real server and test data, for each role that can open it (the real check, 5.7) | 23-Dec-2026 |

## 4. Approaches considered

**When the spec is approved:**

| | A. Spec first, then the mockup | **B. The mockup approves the spec (picked)** |
|---|---|---|
| Stops for the user | 2 | 1 |
| Locked rule "a spec is approved before its code is written" | Unchanged | Becomes "before its server code is written"; a mockup may come first |
| A change after seeing the screen | Edits an approved spec | A plain edit: nothing is approved yet |

The user picked B on 23-Dec-2026: they approve what they saw, and sam stops once.

**Where the dummy data comes from:**

| | **Answers in the API client, "Mock Mode" (picked)** | Data typed inside each screen | A network mock package, such as MSW |
|---|---|---|---|
| Connecting later | No change to the screen: turn the mode off | Rewrite each screen's data code | No change to the screen |
| Any stack | Yes, where the frontend has one API client (sam's code rules already ask for one) | Yes | Browser frontends only |
| Extra packages | None | None | One, plus a service worker |

**A separate command, not an option of `/sam:build`:** the user asked for `/sam:mockup-screen`, and build is already sam's longest skill.

## 5. How it works

### 5.1 The command

`/sam:mockup-screen <screen ID> [<screen ID> …] [what to change] [answers such as Q-03: (b)]`

Frontmatter like build's: `model: sonnet`, `effort: high`, `disable-model-invocation: true`, and an `argument-hint`. It is part of step 3 (Build): it has no row of its own in Step Progress, and it sets step 3 to 🔄 Working if it is ⏳ Waiting.

### 5.2 Before it starts

1. **Check first**, as build does: `rules.md` §5 items 1–3. Step 2 (Database) must be ✅ Done. The project's frontend must get its data from the API through one API client (the Stack and Folders in `project.md`). If its pages are made on the server instead, say "Mockups need a frontend that gets its data from the API. This project's pages are made on the server, so build its screens with `/sam:build`." and stop.
2. Read `rules.md`, `conventions.md`, `docs/standards/`, the screen list and `docs/database/_index.md`.
3. **Say the model:** "⚙️ Mockups run on Sonnet with high effort: a screen from a clear spec. Connecting a screen to the API ends with the build reviewer on Opus."
4. **Each screen named**, by its status:

| Status | What happens |
|---|---|
| 📋 Listed | Write its spec (5.4), then its mockup |
| 📝 Spec written | Check the spec against its sources, as build does, then build the mockup |
| 📝 Spec written, with a mockup from sam 0.1 in its Build Record | Treated as 🎨 Mockup ready: check the mockup against today's spec, fix what differs, then ask for approval (5.6) |
| 🎨 Mockup ready | Go on: apply answers or the change typed after the command; check again if the spec changed since the mockup was built; then ask for approval |
| ✅ Spec approved, not built, no mockup | Build the mockup. Approving it then covers its look, and any change to the spec |
| ✅ Spec approved, with an approved mockup, not connected yet | Connect it (5.7) |
| 🔨 Building | If its Mockup part shows an approved mockup, go on connecting it (5.7). Otherwise `/sam:build` is building it: say so, and skip it |
| 🎉 Done or ✏️ Spec changed | Already built: say so, and skip it. To change it: edit its spec, then run `/sam:build <screen ID>` |
| ⏸️ Later | Skip it, and say why |
| Not in the screen list | Say so, and stop: screens are added by `/sam:init` |

### 5.3 Mock Mode: what a project needs

What any stack's Mock Mode must do:

1. **One switch, in the one API client.** With it on (a development mode, such as Vite's `--mode mock`), dummy answers replace the server; with it off, nothing changes. **The normal build never contains the dummy data.**
2. **Answers by endpoint** (`METHOD /path`, with its path parameters), with the API's own response shape and status codes (`api-rules.md`), made from the spec's examples (spec section 10, and `docs/api/shared.md`).
3. **States to pick from:** a small panel, shown only in Mock Mode, that shows each state, each error and each role, with a sample person for each role who is already logged in.
4. **A short delay** before each answer, so that the loading state can be seen.
5. **Screenshots:** the project's screenshot script if it has one; otherwise Playwright, from the test tools.

Its folder is the "Sample data" row in `code-rules.md` (StudentSync: `src/mocks/`).

**A project without Mock Mode** gets it on its first mockup:
- If `code-rules.md` still says "(decide in the first `/sam:build`)", the common code comes first, as build §3 says, but only its frontend half (UI components, layout, the API client, constants, routes). The backend half waits for the first connection.
- Then sam proposes the Mock Mode folder and the switch, and asks once (header `Mock Mode`): **Set it up** / **I'll set it up myself**. It writes the answer into `code-rules.md` (the "Sample data" row, confirmed with the user).

StudentSync already has it (`npm run dev:mock`, `src/mocks/`): sam adds each screen's answers and states there.

### 5.4 Building one mockup

1. **The spec**, if it has none yet: written as build §1 says (the template, a Source for everything, questions instead of guesses, shared endpoints in `shared.md`, a layout sketch for showcase screens). Each endpoint's examples hold the data that the mockup will show.
2. **The screen**, as build §4 item 3 says: the UI kit, the design level, messages and fixed values from the constants, and nothing that the spec doesn't say. All its data goes through the API client. It gets its route and its place in each role's menu.
3. **The dummy data:** an answer for every endpoint it calls (its own and the shared ones), with realistic values in the project's locale (₹, +91, DD-Mon-YYYY), for every role that can open it, and an answer for each error in the endpoints' tables.
4. **Nothing on the server:** no database change, no endpoint, no API test.
5. **States:** every state its design level needs (`design-system.md`), plus each error message of its endpoints and each role.
6. **Screenshots** of those states on desktop and mobile, in the screen's `desktop/` and `mobile/` folders. sam looks at them and fixes what differs from the spec and `design-system.md`, up to 2 rounds.
7. **Record it** in the Build Record's new part, `### Mockup` (5.8). Set the status to 🎨 Mockup ready in the spec and the screen list, and add a Change History row.

### 5.5 The check by a second agent

A new agent, `mockup-reviewer`: Sonnet, high effort, read-only, like build-reviewer. One check per run, covering every mockup of the run. It checks that:

1. Every field, button, message, role difference and navigation in the spec is on the screen, and nothing more.
2. Every state the design level needs, each endpoint error and each role can be picked in Mock Mode, with screenshots where this design says.
3. The dummy data has the exact shape of the spec's examples (fields, types, response shape, codes): connecting must need no change to the screen.
4. The screen gets data only through the API client: no dummy data inside the screen, and no Mock Mode in the normal build.
5. The code rules hold: common components used, no copied code, no fixed values inside the screen.
6. The design level and `design-system.md` are met (formats, messages, accessibility basics), from the code and the screenshots.

Its report has the same format as build-reviewer's: `❌ Must fix` · `⚠️ Client decision` · `💡 Could improve`, then a count line and "Reviewed on <model>". sam fixes every ❌ before the user sees the mockup; a ⚠️ becomes a question.

### 5.6 Approval

1. **A summary** of at most 8 lines (`rules.md` §9): how to open the mockup (`npm run dev:mock`, then the address), what to check first, the 🔴 questions, the files.
2. **One AskUserQuestion**, with one question per screen (at most 4 screens per round), header = the screen ID: "Approve the mockup of SCR-TSK-01 My Tasks, with its spec? Approving means the screen looks and works as you want; sam then connects it to the real API." Options: **Approve** · **Change something** · **Not yet**.
3. **A team** (People in `project.md`): ask whether they have all seen and approved it (`rules.md` §9 item 4).
4. **Change something:** the user says what. Each change is sorted, and the spec changes first, then the mockup:

   | Kind of change | What changes |
   |---|---|
   | Look only | The screen, and the layout sketch of a showcase screen |
   | What the screen does (fields, buttons, messages, roles) | The spec's sections 4–9, then the screen and the dummy data |
   | An endpoint | Its block in the spec or in `shared.md` (naming the other screens that use it), then the dummy data. If it is already built and built screens use it: adding (a new field in the answer, a new optional input) is fine. Changing or removing what is there is asked first (header `Endpoint`), naming those screens: **Change it, and update those screens** / **Keep it, and change the mockup instead** |
   | The database | A new column or table is fine; changing one that exists is asked first (`rules.md` §6) |

   Each round is a row in the Mockup part. The reviewer runs again only when a round changed what the screen does or an endpoint; a look-only round gets sam's own check. Then sam asks again.
5. **Not yet:** it stays 🎨 Mockup ready, and sam says: "Run `/sam:mockup-screen SCR-TSK-01` again when you've looked, or type what to change after it."
6. **Approve:** the spec becomes ✅ Spec approved, with the approval in its Mockup part and a Change History row, and the screen list too. If every spec of its module is now approved, the module's row goes into Module Approvals (`conventions.md` §3); otherwise build adds it when it approves the rest. Then sam connects the screen, in the same run.

### 5.7 Connecting it to the API

**When it can connect.** Connecting needs what every endpoint needs: the backend common code (build §3, its backend half), and the login and roles module, the first module in build order (`conventions.md` §2), 🎉 Done, unless the screen belongs to that module. Until then, an approved mockup waits as "✅ Spec approved, with an approved mockup, not connected yet", and the summary says so. `/sam:build` connects it when it reaches the screen's module, or a later `/sam:mockup-screen` does once login is done. The mockup itself needs nothing from the server, so it can be made at any time after step 2.

1. Status 🔨 Building.
2. As build §4 says, for this screen: the database change (item 1), the endpoints (item 2) and the tests (item 4), each from the spec. A table it reads that doesn't exist yet is added, and its tests make their own data in the test database. An endpoint that another screen already built is reused as it is. If this screen's approved spec changed it (5.6), it is changed, and the built screens that use it are brought in line in the same run: their specs become ✏️ Spec changed and are updated (`running-again.md` §4), and their tests run again. The screen's own code doesn't change: it already calls the API client.
3. If the real endpoint and the dummy data ever differ, the spec decides, and the other one is brought in line with it.
4. Run its tests with all the earlier ones, and its browser test if its spec says `Browser test: Yes`.
5. **The real check** (decided with the user, 23-Dec-2026). Start the API on the test database, with a few sample records for each role (never real data), and the frontend in its normal mode, with Mock Mode off. For each role that can open the screen, log in as its sample person, open the screen's normal view, and check that it shows its data with no error message. Fix what fails (the spec decides, item 3), up to 2 rounds, then run the tests again. It uses the browser tool the project already has for the login module's browser test. It is a check, not a new browser test kept in the suite, unless the spec says `Browser test: Yes`. Its result goes in the Mockup part (5.8).
6. The dummy data stays in the Mock Mode folder, for screenshots and demos, out of the normal build, and keeps matching the spec.
7. **Review:** `sam:build-reviewer` (Opus) on the screens connected in this run, and on any screens brought in line because an endpoint changed, not the whole module. Fix every ❌, run the tests again, and write the result in the Build Record.
8. 🎉 Done when its tests pass, the real check passed, and it has no open 🔴 bug. The module's "Done on" and step 3's ✅ Done follow build §5 item 3.
9. A summary (at most 8 lines), and the next command.

A run that stops after the approval: the next `/sam:mockup-screen` or `/sam:build` sees "✅ Spec approved, with an approved mockup, not connected" and connects the screen.

### 5.8 What the spec records

The Build Record (section 14) gets an optional part, `### Mockup`, shaped like the one StudentSync's SCR-TSK-01 already has from sam 0.1:
- How to open it: the command and the address
- The code folder
- A table of the states, with links to their screenshots
- The review: date, model, found and fixed
- Rounds: Round · Date · Feedback · Kind · Status
- Approval: Who · Date
- The real check, after connecting: date, the roles checked, the result

A new screen status, between 📝 Spec written and ✅ Spec approved: **🎨 Mockup ready**, meaning the mockup is built and waits for the user's approval.

## 6. Changes to the rest of sam

| File | Change |
|---|---|
| `skills/mockup-screen/SKILL.md` | New |
| `agents/mockup-reviewer.md` | New |
| `shared/rules.md` | The locked rule (§3) becomes "A screen's spec is approved before its server code is written; a mockup with dummy data may come first, and is approved together with its spec". Rule 6, and the reviewers in rule 5 |
| `shared/conventions.md` | 🎨 Mockup ready (§5); the Build Record's Mockup part (§8); mockup-screen as part of step 3 (§2) |
| `skills/build/SKILL.md` | Skip 🎨 screens (no spec rewrite, not in the module's approval, not built), and 📝 screens with a 0.1 mockup; connect a screen with an approved mockup instead of building it again; the summary names the screens waiting for a look |
| `skills/build/templates/screen.md` | The optional Mockup part |
| `agents/build-reviewer.md` | Dummy data out of the normal build, and matching the spec |
| `skills/init/defaults/code-rules.md` | A "Sample data" row: "(only for `/sam:mockup-screen`: decided on the first mockup)" |
| `skills/init/defaults/design-system.md` | A mockup shows the states of its design level |
| `shared/upgrading-from-0.1.md` | A 0.1 mockup whose spec isn't approved is approved by looking at it, with `/sam:mockup-screen` |
| `PLAN.md` | §1 (mockups are no longer "Not now"), §3 models, §4.3 or a new §4.4, §6 statuses, §8 locked rules, §9 folders, §10 roadmap (alpha.4) |
| `README.md` | The commands table, Building screens, the locked rules, the Status line |
| `CHANGELOG.md` | `[0.2.0-alpha.4]` |
| `.claude-plugin/plugin.json` | Version `0.2.0-alpha.4` |
| `scripts/check_links.py` | No change expected (it compares a screen's status in the list and in its spec); add a test for a 🎨 screen |

## 7. Models

| Part | Model · effort | Why |
|---|---|---|
| `/sam:mockup-screen` | Sonnet · high | A screen from a clear spec |
| `mockup-reviewer` | Sonnet · high | Compares a screen with its spec |
| Connecting: `build-reviewer` | Opus · high, once per run | Security, permissions and rules |

## 8. How we know it works

1. The script tests and `claude plugin validate --strict .` pass.
2. A second agent reviews the new skill and agent before the user sees them.
3. A real run on StudentSync, end to end, with no help by hand: one new screen (spec → mockup → approval → connect) and one 0.1 mockup (the 🎨 path). The user picks the screens, and sees the expected cost first.
4. After the run: the screen is 🎉 Done, its tests pass, the real check passed for each role, both reviewers ran, the screen's code didn't change when it was connected (or only where the real check found a difference, which the spec settled), and the normal build holds no dummy data.

## 9. Constraints

- sam's rules: simple English; at most 4 questions per round; agents in the foreground; save as you go; files that may hold secrets are never opened; only what the spec says.
- Any stack: the skill must not assume React or axios. StudentSync is the example, not the rule.
- Step 2 (Database) is done first (non-goals).
- Versions and commits as `CONTRIBUTING.md` says: `0.2.0-alpha.4`, work on a branch, and commit and push only when the user says.

## 10. Left to the builder

- The wording of the skill and the agent, and whether the skill needs templates of its own.
- What a project's Mock Mode panel looks like (StudentSync's toolbar is one way).
- A fixed "today" for screenshots, so that they can be taken again the same way.
- How each stack keeps the dummy data out of the normal build.
- The commit scope of the new skill (`CONTRIBUTING.md`'s list has no `mockup` yet).

## 11. Calls made while writing this design (for the user to check)

The user didn't decide these; the designer did, following sam's rules. Each can still be changed.

1. **Connecting waits for login.** An approved mockup is connected only when the backend common code and the login and roles module are 🎉 Done (5.7). Until then it waits, approved; the mockup itself can come at any time after step 2.
2. **A built endpoint that a mockup wants to change.** Adding to it is fine. Changing or removing what is there is asked first, naming the built screens that use it; on yes, the same run brings them in line, tests them again and has them reviewed (5.6, 5.7). This follows the database rule in `rules.md` §6.
3. **Pages made on the server** (Razor, Django templates, Laravel Blade): not supported; the command says so and points to `/sam:build` (5.2).
4. **Step 2 (Database) comes first:** no mockups before the database is approved.
5. **Reviews:** one `mockup-reviewer` check per run (Sonnet); the build reviewer (Opus) only on the screens connected or brought in line in the run.
6. **Screenshots for every mockup**, at every design level (build takes them only for showcase screens), because the user approves by looking.
7. **The dummy data stays after connecting**, for screenshots and demos, and is kept out of the normal build.
8. **A sam 0.1 mockup whose spec isn't approved** is treated as 🎨 Mockup ready, so it is approved by looking at it.
9. **At most 4 screens per approval round**, because one AskUserQuestion holds at most 4 questions.

## 12. Added by the final review (24-Dec-2026)

The review of the whole branch found cases that this design didn't settle. What the skills do now, beyond the sections above:

1. **"Approved mockup" and "not connected yet" are defined once**, in `conventions.md` §5, for both commands. An approval from sam 0.1 counts only when the spec is already approved. "Not connected yet" means the screen was never 🎉 Done. The Change History row `Mockup connected` tells it later, whatever the status is. After that the mockup is history, and `/sam:build` changes the screen like any other built one.
2. **A run that stops right after Approve** is finished by the next `/sam:mockup-screen` or `/sam:build`, without asking again (5.6).
3. **An approved mockup can change until it is connected.** A typed change, an answer or a changed spec is a round: its approval is taken back, and the user looks again (5.2, 5.6).
4. **A change is typed under Other, in the question itself**, or after the command: a plain-text reply would run on the session's model (5.6 item 4). Approved screens go first, and a screen that waits never holds them back.
5. **Change it, and update those screens** marks the built screens ✏️ Spec changed at once. Connecting updates them, and they are 🎉 Done again. Another mockup that uses the endpoint gets its own round (5.6, 5.7).
6. **The normal build check.** sam runs the frontend's normal build and searches it for the dummy data: after Mock Mode is set up, and in every run that connects a screen (5.3, 5.7).
7. **`/sam:build` never passes over the login and roles module**, because every other module needs it. A mockup that was started but not finished waits too (6).
8. **In the login module**, a screen that needs a logged-in user waits for the login screen (5.7).
9. **The first mockup also decides the brand and the layout**, and adds the browser tool for the screenshots (5.3).
10. **Module Approvals:** whichever command approves the module's last spec adds its row (5.6 item 6).
11. **A port that is taken.** The user's own app may run while sam works, with real data behind it. sam leaves it alone and starts its own copy on a free port, for the screenshots and for the real check (`rules.md` §6).
