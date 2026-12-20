# Contributing to sam

sam belongs to Samarth Mehta. Anyone can suggest a change; the owner decides and releases it ([PLAN.md](PLAN.md) §8).

## Asking for a change

- **A bug or an idea:** open an issue on GitHub. Say which version of sam you have, which command you ran, what you expected and what happened.
- **A change you made:** open a pull request against `main`. Keep it to one change, add one line about it under `## [Unreleased]` in [CHANGELOG.md](CHANGELOG.md), and run the script tests from the sam folder:

  ```
  python -m unittest discover -s scripts/tests
  ```

- Don't change the version number in a pull request: the owner sets it when releasing.

## Version numbers

sam uses [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`, for example `0.2.1`.

| Part | Goes up when | Example |
|---|---|---|
| PATCH | A fix: a step works better, and nothing a project already has needs to change | 0.2.0 → 0.2.1 |
| MINOR | Something new: a new step, a new option, or a change to the files sam writes | 0.2.1 → 0.3.0 |
| MAJOR | sam is ready for everyday use (1.0.0); after that, a change that breaks projects made with an older version | 0.9.0 → 1.0.0 · 1.4.2 → 2.0.0 |

- When one part goes up, the parts after it go back to 0: 0.2.3 → 0.3.0.
- Below 1.0.0, a MINOR version may change the files sam writes. The changelog then says so, and sam upgrades older projects itself where it can, as 0.2.0 does for projects started on 0.1.0.
- The version lives in one place: `"version"` in `.claude-plugin/plugin.json`. The changelog, the git tag and the header of PLAN.md follow it.
- A version still being built stays on its own branch (for example `v0.2-three-steps`), so `main` is always the version people install.

## Releasing (owner)

1. In CHANGELOG.md, rename `## [Unreleased]` to the version and the day: `## [0.2.0] — 2027-01-05`, and add its link at the bottom.
2. Check that `.claude-plugin/plugin.json` and the header of PLAN.md give the same version.
3. Merge the branch into `main`, and tag the merge: `git tag -a v0.2.0 -m "sam 0.2.0"`.
4. Push `main` and the tag: `git push origin main v0.2.0`.

## Commit messages

One line, `type(scope): what changed`, in the present tense and at most about 70 characters. If the reason isn't obvious, add an empty line and then the reason.

| Type | For |
|---|---|
| `feat` | A new command, step or option |
| `fix` | A bug fix |
| `docs` | PLAN.md, README, CHANGELOG, wording in templates |
| `refactor` | A change that doesn't change what sam does |
| `test` | Tests only |
| `chore` | Version numbers, tooling, files nobody reads |

The scope is the part it touches: `init`, `db`, `build`, `status`, `agents`, `scripts`, `plan`, `release`.

Examples:
- `feat(build): add design levels basic, standard and showcase`
- `fix(init): ask about the team only once`
- `docs(plan): give every screen its own folder`
- `chore(release): 0.2.0`
