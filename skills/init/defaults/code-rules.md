# Code Rules

> Step 0 · Last updated: <date>
> How the code is organised, so that it stays simple and easy to read. These rules are for the developers. sam follows them whenever it writes code (from step 7, mockups, onwards).

## 1. Common code lives in one place

Code that more than one screen or API uses is **common code**. It is written once, in its common folder, and every screen uses it from there. Each screen keeps only its own code.

| Kind of common code | Examples | Folder |
|---|---|---|
| UI components | Buttons, inputs, tables, dialogs, status badges, the page header, the empty, loading and error states | (decide in step 7) |
| Layout | The menu, the top bar, the page frame | (decide in step 7) |
| API calls | One API client: the base address, the login token, error handling, the Mock Mode switch | (decide in step 7) |
| Helpers | Formatting dates, money and phone numbers (the locale in `docs/project.md`), validation | (decide in step 7) |
| Constants | Statuses, roles, routes, messages, limits, setting names | (decide in step 7) |
| Types | The shapes of the API's data | (decide in step 7) |
| Backend common code | The base for every table (the standard columns in `db-rules.md`), the response format (`api-rules.md`), error handling, permission checks, logging | (decide in step 7) |

**Confirmed with the user:** (asked in step 7, before the first screen is built)

## 2. Rules

1. **Look before you write.** Before writing new code, check the common folders. If it already exists, use it.
2. **Write it once.** When a second screen needs the same code, move it into its common folder and use it from both. Never copy and paste code between screens.
3. **No fixed values inside screens.** Statuses, roles, messages, limits, addresses and colours come from the constants, the settings or the theme, never typed straight into a screen.
4. **No secrets in code.** Passwords, keys and connection strings come from the environment or a secrets store, read in one settings file.
5. **One job per file.** A component, class or function does one thing. Split files that grow too big.
6. **Clear names.** Follow `naming-rules.md`. A name says what the thing is or does.
7. **Change common code carefully.** A change there affects every screen that uses it: check those screens, and run their tests.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created from sam's defaults | Step 0 |
