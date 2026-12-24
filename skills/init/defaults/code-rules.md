# Code Rules

> Step 1 · Last updated: <date>
> How the code is organised and tested, so that it stays simple and easy to read. These rules are for the developers, and sam follows them whenever it writes code (step 3, `/sam:build`).

## 1. Common code lives in one place

Code that more than one screen or endpoint uses is **common code**. It is written once, in its common folder, and every screen uses it from there. Each screen keeps only its own code.

| Kind of common code | Examples | Folder |
|---|---|---|
| UI components | Buttons, inputs, tables, dialogs, status badges, the page header, the empty, loading and error states | (decide in the first `/sam:build`) |
| Layout | The menu, the top bar, the page frame | (decide in the first `/sam:build`) |
| API calls | One API client: the base address, the login token, error handling, and the Mock Mode switch, in a project with mockups | (decide in the first `/sam:build`) |
| Helpers | Formatting dates, money and phone numbers (the locale in `docs/project.md`), validation | (decide in the first `/sam:build`) |
| Constants | Statuses, roles, routes, messages, limits, setting names | (decide in the first `/sam:build`) |
| Types | The shapes of the API's data | (decide in the first `/sam:build`) |
| Sample data | Mock Mode's dummy answers, shaped like the API's, and its states panel; never in the normal build | (only for `/sam:mockup-screen`: decided on the first mockup) |
| Backend common code | The base for every table (the standard columns in `db-rules.md`), the response format (`api-rules.md`), error handling, permission checks, logging | (decide in the first `/sam:build`) |

**Confirmed with the user:** (asked in the first `/sam:build`, or in the first `/sam:mockup-screen` for the frontend and the sample data, before the first screen is built)

## 2. Rules

1. **The spec comes first.** A screen does what its spec (`docs/screens/<screen folder>/spec.md`) says, and nothing more. To change a screen, change its spec first; then the code follows. When code changed by hand disagrees with its spec, sam stops and asks which one is right.
2. **Look before you write.** Before writing new code, check the common folders. If it already exists, use it.
3. **Write it once.** When a second screen needs the same code, move it into its common folder and use it from both. Never copy and paste code between screens.
4. **No fixed values inside screens.** Statuses, roles, messages, limits, addresses and colours come from the constants, the settings or the theme, never typed straight into a screen.
5. **No secrets in code.** Passwords, keys and connection strings come from the environment or a secrets store, read in one settings file.
6. **One job per file.** A component, class or function does one thing. Split files that grow too big.
7. **Clear names.** Follow `naming-rules.md`. A name says what the thing is or does.
8. **Change common code carefully.** A change there affects every screen that uses it: check those screens, and run their tests.

## 3. Tests

Fast by default, with the test tools in `docs/project.md`:

- **Every endpoint** has API tests (success, and each error in its spec) and permission tests (each role allowed or refused). They run after each screen, together with all earlier tests.
- **Browser tests** only for login, money (fees, payments) and screens whose spec says `Browser test: Yes`. They run once, at the end of each module.
- Tests run on a **separate test database**, never on real data.
- Each test has its number from the spec (`T1`, `T2` …), so the spec's Requirements Covered can name it.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created from sam's defaults | Step 1 |
