# Changelog

Every change to sam that a user would notice is written here, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the version numbers follow [Semantic Versioning](https://semver.org/): see [CONTRIBUTING.md](CONTRIBUTING.md#version-numbers).

## [Unreleased]

## [0.2.0-alpha.4] — 2026-12-24

Mockups come back, for the screens you pick: `/sam:mockup-screen`. Like `/sam:build`, it needs a project in the 0.2 layout with its database approved. It was reviewed and tested, but not yet run from start to end on a real project. **`/sam:status` is still 0.1.0's: it isn't made for 0.2's 3 steps and new statuses yet.** Still to come in 0.2.0 ([PLAN.md](PLAN.md) §10): the commands `/sam:init` and `/sam:db` with their reviewers, and `/sam:status` for the 3 steps.

### Added
- `/sam:mockup-screen <screen ID> …`, part of step 3: for the screens you pick, it builds the real screen on dummy data first, with nothing on the server. A second agent checks it, and you approve it together with its spec, once per screen, or type a change in the same question. Then the same run connects it to the real API (its database change, endpoints and tests) and marks it 🎉 Done; a screen outside the login module waits until login is done. A project whose pages are made on the server is told to use `/sam:build`.
- The `mockup-reviewer` agent: checks the mockups of one run against their specs, on Sonnet (everything the spec says and nothing more, the states, the shape of the dummy data, no dummy data in the normal build, the code rules, the design). It only reads.
- The screen status `🎨 Mockup ready`, between `📝 Spec written` and `✅ Spec approved`: the mockup is built and waits for your approval. Only screens with a mockup use it. The spec's Build Record gets an optional `### Mockup` part: how to open it, its states and screenshots, the review, the rounds of feedback, the approval, the real check and the normal build check.
- Mock Mode, the rules every stack's version follows: one switch in the one API client, dummy answers shaped like the spec's endpoint examples, a panel to pick each state, error and role, a short delay, and nothing of it in the normal build. A project without Mock Mode is offered it on its first mockup, with one question; the frontend's common code, the brand and the layout come first if they aren't decided yet.
- The real check: before a connected screen is 🎉 Done, sam opens it as each role that can open it, with the real API on the test database and Mock Mode off.
- The normal build check: after Mock Mode is set up, and in every run that connects a mockup, sam runs the frontend's normal build and searches it for the dummy data.
- An MIT license (`LICENSE`): you may use, change and share sam, as long as the license text stays with it.

### Changed
- The locked rule of step 3 now lets a mockup come first: "A screen's spec is approved before its server code is written; a mockup with dummy data may come first, and is approved together with its spec."
- `/sam:build` leaves a screen that waits for a mockup approval alone (it doesn't rewrite, approve or build it) and names it in its summary. It connects an approved mockup instead of building it again. With no argument, it passes over a module whose unfinished screens all wait for a mockup, except the login and roles module, which every other module needs.
- On its first run, `/sam:build` asks for the brand and the layout together with the folders, if `design-system.md` still leaves them open.
- When a built screen changes, the change is always reviewed, also when a run stops before the review. The summary of `/sam:build` names the screens of finished modules that aren't 🎉 Done.
- The `build-reviewer` agent also checks the screens that one `/sam:mockup-screen` run connected, that no dummy data gets into the normal build, and that a connected screen's dummy data still matches its spec. It also names every kind of file that may hold a password, and never searches them.
- The default standards: `code-rules.md` gets a "Sample data" row for Mock Mode's folder (decided on the first mockup), and its API client row adds the Mock Mode switch, in a project with mockups. `design-system.md` says that a mockup shows the states of its design level, with screenshots at every level.
- Every command may read sam's own files without asking you first. sam's folder is outside your project, so Claude Code asked for permission before a command could read its rules. Nothing else is allowed by this.
- The shared rules: when the port of the app's API or frontend is taken, sam leaves the program on it alone. It starts its own copy on a free port, or asks you to close the other one, and never tests or photographs an app it didn't start.
- The upgrade from 0.1: a screen built as a mockup in 0.1 is still not built again, but you now approve it by looking at it, with `/sam:mockup-screen`, which then connects it. One whose spec is already approved is just connected. Its 0.1 notes, review and approval stay in the spec as history.

## [0.2.0-alpha.3] — 2026-12-21

### Removed
- 0.1.0's step commands `/sam:learn-domain`, `/sam:read-srs`, `/sam:map-users` and `/sam:list-screens`, and their four reviewer agents. Their work moves into 0.2's `/sam:init`, which isn't written yet; until then, steps 1 to 4 need sam 0.1.0. `/sam:init` (still 0.1.0's) now ends by saying so.

## [0.2.0-alpha.2] — 2026-12-20

The first command of 0.2.0: `/sam:build`. **The other commands are still 0.1.0's.** `/sam:build` needs a project in the 0.2 layout with its database approved; a project started on 0.1.0 is offered the upgrade first (`shared/upgrading-from-0.1.md`).

### Added
- `/sam:build`: builds one module at a time. It writes the module's missing screen specs, asks for one approval, makes the common code on the first run, then builds each screen (its database change, endpoints, screen and tests) and records it in the spec's Build Record. Browser tests only for login, money and screens that ask for one. It also changes a built screen whose spec changed, fixes its bugs and sets its design level.
- The templates of a screen spec and of `docs/api/shared.md`.
- The `build-reviewer` agent: checks a built module once, on Opus (endpoints, permissions, errors, security, the screens, the code rules and the tests). It only reads.
- Specs of things that aren't screens go in `docs/screens/not-screens/`.

## [0.2.0-alpha.1] — 2026-12-20

A first look at 0.2.0: its plan, rules and file formats. **The commands are still 0.1.0's, made for 0.1.0's rules:** to use sam on a project, install 0.1.0 until 0.2.0 is out (see the README).

### Changed
- 3 steps instead of 10: `/sam:init` (setup, domain, requirements, users and the screen list), `/sam:db` (the database) and `/sam:build` (the screens, one module at a time), each with one reviewer and one approval (one per module in build).
- One spec per screen, in the screen's own folder (`spec.md`, with its screenshots in `desktop/` and `mobile/`), holding its endpoints, tests, Build Record and bugs. Every change to a screen starts in its spec. Endpoints that several screens use go in `docs/api/shared.md`.
- Screen statuses: 📋 Listed → 📝 Spec written → ✅ Spec approved → 🔨 Building → 🎉 Done, and ✏️ Spec changed.
- Design levels for screens: `basic`, `standard` (the default) and `showcase`, defined in the default design system.
- The shared rules: a core that every step reads (`shared/rules.md`, half its old size), and files read only when needed: running a step again, writing questions, answering them, moving a part to a stronger model, and upgrading from 0.1.
- A step that runs again reads where things stand instead of showing a menu. Answers to questions can be typed after the command (`/sam:init Q-03: (b)`).
- Approval summaries have at most 8 lines.
- The default standards: common code and the brand are decided in the first `/sam:build`; fast tests (browser tests only for login, money and screens that ask for one); database changes after approval. Mock Mode is gone.
- `docs/project.md`: the 3-step progress table, and People asks whether you build alone or with a team.
- `check_links.py` finds each screen's spec in its own folder.
- The README describes the three commands.

### Added
- How to upgrade a project started on 0.1.0 (`shared/upgrading-from-0.1.md`).
- This changelog, and a guide to version numbers and commit messages ([CONTRIBUTING.md](CONTRIBUTING.md)).

### Removed
- From the plan and the rules: mockups in Mock Mode, the separate API step, deployment and change requests. They are parked for later (PLAN.md §10).

## [0.1.0] — 2026-12-12

The first version: steps 0–4 of the original plan, and progress.

### Added
- `/sam:init`: sets up a project (stack, people, standards).
- `/sam:learn-domain`: how the business works: overview, glossary, main things, business and legal rules.
- `/sam:read-srs`: modules, features, measurable targets, questions for the client and a coverage check, from a PDF, Word or md SRS.
- `/sam:map-users`: roles, permissions, who sees which records, and workflows.
- `/sam:list-screens`: one file per screen, the things that aren't screens, and each role's menu.
- `/sam:status`: progress, open questions and the next command.
- A reviewer agent for each of steps 1–4, and the `expert` agent for hard parts.
- Scripts for Word and PDF files, SRS changes and the links between documents, with tests.

[Unreleased]: https://github.com/TheSamarthMehta/sam/compare/v0.2.0-alpha.4...HEAD
[0.2.0-alpha.4]: https://github.com/TheSamarthMehta/sam/compare/v0.2.0-alpha.3...v0.2.0-alpha.4
[0.2.0-alpha.3]: https://github.com/TheSamarthMehta/sam/compare/v0.2.0-alpha.2...v0.2.0-alpha.3
[0.2.0-alpha.2]: https://github.com/TheSamarthMehta/sam/compare/v0.2.0-alpha.1...v0.2.0-alpha.2
[0.2.0-alpha.1]: https://github.com/TheSamarthMehta/sam/compare/v0.1.0...v0.2.0-alpha.1
[0.1.0]: https://github.com/TheSamarthMehta/sam/releases/tag/v0.1.0
