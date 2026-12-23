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
- `main` is what people install. A version that isn't finished goes there as a **pre-release**, `0.2.0-alpha.1`, `0.2.0-alpha.2` …, and the changelog and the README say what works in it. The finished version drops the suffix: `0.2.0`. Every version, pre-releases too, gets a different number, because Claude Code keeps each installed version in its own folder.
- A tagged version never changes, so anyone can still install it (the README says how).

## Releasing (owner)

The same for a pre-release (`0.2.0-alpha.2`) and a finished version (`0.2.0`):

1. In CHANGELOG.md, move what is under `## [Unreleased]` into a new section with the version and the day, such as `## [0.2.0] — 2027-01-05`, and add its link at the bottom.
2. Set the version in `.claude-plugin/plugin.json`, and check that the header of PLAN.md and the README's Status line agree with it.
3. Check the plugin (`claude plugin validate .`) and run the script tests.
4. Commit on `main` (`chore(release): 0.2.0`), and tag the commit: `git tag -a v0.2.0 -m "sam 0.2.0"`.
5. Push `main` and the tag: `git push origin main v0.2.0`.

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

The scope is the part it touches: `init`, `db`, `build`, `mockup` (the mockup-screen skill), `status`, `agents`, `scripts`, `rules` (sam's shared rules and formats), `plan`, `release`.

Examples:
- `feat(build): add design levels basic, standard and showcase`
- `fix(init): ask about the team only once`
- `docs(plan): give every screen its own folder`
- `chore(release): 0.2.0`
