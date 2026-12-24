# sam — Spec → Approve → Make

Claude Code skills that take **any** software project from its SRS to working, tested screens, in three commands. You approve each step before the next one starts, and everything is tracked in md files inside your project: no Jira, no extra tools.

> **Status: 0.2.0-alpha.4, a first look at version 0.2.0.** Its plan, rules and file formats are written. `/sam:build` is in, and so is `/sam:mockup-screen`, new in this version (reviewed and tested, but not yet run from start to end on a real project). `/sam:init` and `/sam:db` are being built ([PLAN.md](PLAN.md) §10). 0.1.0's step commands (`/sam:learn-domain`, `/sam:read-srs`, `/sam:map-users`, `/sam:list-screens`) are gone: their work moves into 0.2's `/sam:init`. Until that is written, the plugin keeps 0.1.0's `/sam:init` and `/sam:status`, which were made for 0.1.0's rules. To use sam on a project today, install 0.1.0 (see [Install](#install)). What changed in each version: [CHANGELOG.md](CHANGELOG.md).

## How it works

| # | Command | What it does | You approve |
|---|---|---|---|
| 1 | `/sam:init` | Sets up the project, reads the SRS, and writes the domain, the requirements, the roles and the list of screens | Once |
| 2 | `/sam:db` | Designs the database, and checks it against the screen list | Once |
| 3 | `/sam:build` | Writes one spec per screen, then builds its endpoints, the screen and its tests, one module at a time | Once per module |
| Any time in step 3 | `/sam:mockup-screen` | For the screens you pick: a mockup with dummy data first, approved by looking, then connected to the real API ([Mockups first](#mockups-first)) | Once per screen |
| Any time | `/sam:status` | Shows where you are, and the next command | — |

- **One spec per screen.** Every screen has its own folder in `docs/screens/`, with a `spec.md` that says what the screen must do, its endpoints, its tests and how polished it must be. To change a screen, change its spec and build it again: sam changes only what the change touches.
- **A second agent checks every step** before you see it.
- **Ask, don't guess.** Whatever the SRS doesn't say becomes a question for the client, in `docs/requirements/open-questions.md`. A guess is always marked "(assumed)".
- **Any stack.** You describe yours once (`docs/project.md`); sam follows it.

## Install

In Claude Code:

```
/plugin marketplace add TheSamarthMehta/sam
/plugin install sam@sam
```

This installs the newest version (now 0.2.0-alpha.4). Every earlier version stays on GitHub as a tag that never changes: `v0.1.0`, `v0.2.0-alpha.1`, `v0.2.0-alpha.2`, `v0.2.0-alpha.3`, `v0.2.0-alpha.4` (the list: [tags](https://github.com/TheSamarthMehta/sam/tags)). To install one of them, for example 0.1.0, the last finished version, which still has the step commands 1–4, get its files and add that folder instead:

```
git clone --branch v0.1.0 https://github.com/TheSamarthMehta/sam sam-0.1.0
```

```
/plugin marketplace add ./sam-0.1.0
/plugin install sam@sam
```

sam reads PDF files with the free `pdftotext` tool. It comes with Git for Windows. On macOS run `brew install poppler`; on Linux install `poppler-utils`. Word files need Python 3 (no extra packages).

## Start here

1. Open your project folder in Claude Code.
2. Run `/sam:init` and answer a few questions.
3. Check what it wrote, approve it, and run the command it names next. Lost? Run `/sam:status`.

No SRS yet? That's fine: sam asks you about the project instead.

## Building screens

| You type | sam does |
|---|---|
| `/sam:build` | The next module that isn't done |
| `/sam:build APT` | That module |
| `/sam:build SCR-APT-01` | That screen. Already built, and its spec changed since? It changes only what the change touches |
| `/sam:build SCR-APT-01 showcase` | Sets the screen's design level first, then builds it |

Each screen has a **design level**. `/sam:init` suggests one, and you can change it.

| Level | For | What you get |
|---|---|---|
| `basic` | Master lists, settings, simple forms | The UI kit as it comes, with the normal, empty and error states, on desktop and mobile. Fastest |
| `standard` (default) | Most screens | Also the loading and validation states, each role's view, and your project's spacing and type |
| `showcase` | Login, each role's home, the main flow | Also a layout sketch in the spec, polished details, and desktop and mobile screenshots checked against the design. Slowest |

Tests are fast by default: API and permission tests for every endpoint, and browser tests only for login, money and the screens whose spec asks for one. They always run on a separate test database.

### Mockups first

For a screen the client must see first, such as a dashboard or the main flow, type `/sam:mockup-screen SCR-APT-01` (one or more screen IDs):

1. sam writes the screen's spec if it has none, then builds the real screen on dummy data, in **Mock Mode** (a development mode where dummy answers replace the server). Nothing is built on the server yet. A second agent checks the mockup against its spec.
2. You open it and look. The spec's Mockup part says how to open it, for example `npm run dev:mock`, then the address. A small panel lets you pick each state, error and role.
3. You answer **Approve**, **Change something** or **Not yet**, once per screen. Approving the mockup approves its spec too. For a change, type it under **Other**: it goes into the spec first, then the mockup, and sam asks again.
4. In the same run, sam connects the screen to the real API (its database changes, endpoints and tests), opens it as each role with the real API on the test database, checks that the normal build holds no dummy data, and has the code checked. Then it is 🎉 Done. A screen outside the login and roles module waits, approved, until that module is 🎉 Done. Then type `/sam:mockup-screen SCR-APT-01` again, or let `/sam:build` connect it when it reaches the screen's module.

Good to know:

- **When:** before `/sam:build` builds the screen. To change a built screen, change its spec.
- **Not yet** keeps the mockup waiting. Type the command again when you've looked, with a change after it if you want one. With no screen ID, it lists the screens that wait. A run that stops goes on where it stopped.
- **`/sam:build`** doesn't touch a mockup that waits for your approval, and names it in its summary. With no argument it passes over a module whose unfinished screens all wait for a mockup, except the login and roles module, which every other module needs.
- **Mock Mode:** if your project has none, sam offers to set it up on the first mockup. The dummy data stays in the project for demos, and never goes into the normal build.
- **Pages made on the server** (Razor, Django templates, Laravel Blade) can't have mockups: build them with `/sam:build`.

## What sam writes

```
docs/
  project.md                  ← your stack, folders, people and progress
  standards/                  ← naming, API, database and code rules, design system: yours to change
  domain/                     ← overview, glossary, entities, business and legal rules
  requirements/               ← modules and features, targets, open questions, SRS coverage
  roles.md, workflows/        ← who may do what, and the stages things move through
  database/                   ← one file per table, and the script
  screens/
    _index.md                 ← the screen list, with each screen's status
    SCR-APT-01-book-appointment/
      spec.md                 ← the screen's spec
      desktop/, mobile/       ← its screenshots
  api/shared.md               ← endpoints that several screens use
```

## Models

Each command runs on the model its work needs, and tells you which when it starts: Opus for the database and for the checks where a mistake is expensive, Sonnet for most work (mockups and their check too), Haiku for `/sam:status`. When one part is harder than usual (tax, a legal duty, a design trade-off), sam moves just that part up to Opus, at most twice per run without asking, and tells you. Details: [PLAN.md](PLAN.md) §3.

## Customizing for your project

Don't edit the skills: an update would replace your changes. Change your **project's** files instead:

- `docs/project.md`: your stack, folders and people
- `docs/standards/*.md`: naming rules, API rules, database rules, design system (and what each design level gets), code rules (where common code lives, and the tests)

Some rules are locked, because sam depends on them: the database review, approving a spec before its server code is written (a mockup may come first), the spec coming first, a second agent checking every step, and the file formats. Need something the settings can't do? Open an issue or a pull request.

## Contributing

Bugs, ideas and pull requests: [CONTRIBUTING.md](CONTRIBUTING.md). The full design: [PLAN.md](PLAN.md). The rules every step follows: [shared/rules.md](shared/rules.md) and [shared/conventions.md](shared/conventions.md).

The scripts in `scripts/` have tests. Run them from the sam folder:

```
python -m unittest discover -s scripts/tests
```

## License

MIT: see [LICENSE](LICENSE). You may use, change and share sam, as long as the license text stays with it.
