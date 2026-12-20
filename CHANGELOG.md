# Changelog

Every change to sam that a user would notice is written here, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the version numbers follow [Semantic Versioning](https://semver.org/): see [CONTRIBUTING.md](CONTRIBUTING.md#version-numbers).

## [Unreleased] — 0.2.0

Planned in [PLAN.md](PLAN.md), not built yet. It stays on the `v0.2-three-steps` branch until it is built and tested.

### Changed
- 3 steps instead of 10: `/sam:init` (setup, domain, requirements, users and the screen list), `/sam:db` (the database) and `/sam:build` (the screens, one module at a time).
- One spec per screen, in the screen's own folder (`spec.md`, `desktop/`, `mobile/`), holding its endpoints, tests and Build Record. Every change to a screen starts in its spec.
- Design levels for screens: `basic`, `standard` (the default) and `showcase`.
- One reviewer and one approval per step (per module in build), and summaries of at most 8 lines.
- `/sam:init` asks whether you build alone or with a team.

### Added
- An upgrade for projects started on 0.1.0 (PLAN.md §4.5).
- This changelog, and a guide to version numbers and commit messages ([CONTRIBUTING.md](CONTRIBUTING.md)).

### Removed
- Mockups in Mock Mode, the separate API step, deployment and change requests: parked for later (PLAN.md §10).
- `/sam:learn-domain`, `/sam:read-srs`, `/sam:map-users` and `/sam:list-screens`: merged into `/sam:init`.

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

[Unreleased]: https://github.com/TheSamarthMehta/sam/compare/v0.1.0...v0.2-three-steps
[0.1.0]: https://github.com/TheSamarthMehta/sam/releases/tag/v0.1.0
