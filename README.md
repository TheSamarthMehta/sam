# sam — Spec → Approve → Make

Claude Code skills that take **any** software project from its SRS to a live app, one approved step at a time. Everything is tracked in md files inside the project: no Jira, no extra tools.

> **Status:** version 0.1.0 is what you install: steps 0–4 (`init`, `learn-domain`, `read-srs`, `map-users`, `list-screens`) and `status`. Version 0.2.0, with 3 steps (`init`, `db`, `build`), is planned in [PLAN.md](PLAN.md) and being built on the `v0.2-three-steps` branch. What changed in each version: [CHANGELOG.md](CHANGELOG.md). Version numbers, commit messages and pull requests: [CONTRIBUTING.md](CONTRIBUTING.md).

## Install

In Claude Code:

```
/plugin marketplace add TheSamarthMehta/sam
/plugin install sam@sam
```

sam reads PDF files with the free `pdftotext` tool. It comes with Git for Windows. On macOS run `brew install poppler`; on Linux install `poppler-utils`. Word files need Python 3 (no extra packages).

## Start here

1. Open your project folder in Claude Code.
2. Run `/sam:init` and answer a few questions.
3. At the end of each step, sam tells you the next command. Lost? Run `/sam:status`.

No SRS yet? That's fine: sam asks you about the project instead. When you get one, put it anywhere in the project folder and run `/sam:learn-domain` again.

## Commands

sam has 10 steps (0–9). Every step that writes documents or code checks its own work with a separate reviewer agent before you approve it.

| Step | Command | What it does |
|---|---|---|
| 0 | `/sam:init` | Set up a project: stack, people, `docs/project.md` and `docs/standards/` |
| 1 | `/sam:learn-domain` | How the business works: overview, glossary, main things, business and legal rules |
| 2 | `/sam:read-srs` | Read the SRS → modules, features, measurable targets, questions for the client, coverage check |
| 3 | `/sam:map-users` | Roles, who sees which records, permissions table, user count, and the stages each thing moves through, with a flow diagram |
| 4 | `/sam:list-screens` | One md file per screen (who can open it, what it shows, the main fields and buttons), the things that aren't screens, and each role's menu |
| 5 | `/sam:design-db` | One md file per table + script, checked by a reviewer agent *(planned)* |
| 6 | `/sam:define-apis` | One md file per API module *(planned)* |
| 7 | `/sam:build-mockup` | Build each screen in Mock Mode *(planned)* |
| 7 | `/sam:review-screen` | Record feedback and approval, screen by screen *(planned)* |
| 8 | `/sam:build-screen` | Real database + API, mock → real, tests and a code review, screen by screen *(planned)* |
| 9 | `/sam:deploy` | Checklist → deploy → roll back if broken *(planned)* |
| Any time | `/sam:status` | Progress of every step, open questions, and what to do next |
| Any time | `/sam:change-request` | A change request with impact analysis *(planned)* |

## Models and effort

Each command runs on the model and effort its work needs, and tells you which when it starts. Most steps use Sonnet with high effort. The database design and the checks where a mistake is expensive use Opus, and `/sam:status` uses Haiku. Claude Code switches when you type the command. When one part is harder than usual (tax calculations, a legal duty, a design trade-off), sam moves just that part up to Opus by itself, at most twice per run without asking, and tells you. A good default model for sam work is Sonnet with high effort (type `/model`). The full list is in section 3 of [PLAN.md](PLAN.md).

## Customizing for your project

Don't edit the skills. Your changes would be replaced on the next update. Instead, change your **project's** files:

- `docs/project.md`: your stack, folders, people, hosting
- `docs/standards/*.md`: naming rules, API rules, DB rules, design system, code rules (where common code lives)

Need something the settings can't do? Open an issue or a pull request on this repo.

## For sam's developers

The scripts in `scripts/` have tests. Run them from the sam folder:

```
python -m unittest discover -s scripts/tests
```
