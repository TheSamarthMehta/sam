---
name: init
description: Step 0 of sam. Sets up sam in a project. Looks at the project's manifest files to detect the stack, asks about the stack, people and locale, then writes docs/project.md and the project's own standards in docs/standards/. Run once per project, before any other sam step. Run it again to finish an interrupted setup or to change a setting.
argument-hint: "[project name]"
disable-model-invocation: true
model: sonnet
effort: medium
---

# Step 0: Setup

You are setting up **sam** (Spec → Approve → Make) in the current project folder.

## Before you start

1. Read `${CLAUDE_PLUGIN_ROOT}/shared/rules.md` and `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md`. Follow them all the way through. sam's folder is `${CLAUDE_PLUGIN_ROOT}`: where a shared file says `<sam folder>`, use this path.
2. Read sam's version from `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`.
3. The project folder is the current working directory. Everything you write goes under its `docs/` folder.
4. Tell the user (rules §9): "⚙️ Setup runs on Sonnet with medium effort: it asks questions and fills in templates."

## 1. Is sam already set up here?

Check `docs/project.md`:

- **It doesn't exist:** this is a new setup. Go on with section 2.
- **It exists but has no `## Step Progress` table:** it is the project's own file, not sam's. Don't change it. Ask (AskUserQuestion, header `project.md`): **I'll rename mine, then run again** / **Stop**.
- **It exists, and step 0 isn't ✅ Done:** setup was started but not approved. Say: "Setup was started but not finished yet. Let's finish it." Read the file. Ask only for the values that are still `<...>`. Create any `docs/standards/` file that is missing (section 4). Look for an SRS (section 2, last bullet). Then go to section 5.
- **It exists, and step 0 is ✅ Done:** sam is already set up. Show the Stack table in a few lines and ask (AskUserQuestion, header `Setup`): **Change a setting** / **Leave it as it is**. To change a setting:
  1. Ask which one, and update only that part of `docs/project.md`.
  2. If it is the database, UI kit, devices or locale, name the standards file it affects: `naming-rules.md` and `db-rules.md` for the database, `design-system.md` for the others. Ask (header `Standards`): **Update that file too** (recommended) / **Only project.md**. Change only the affected section, and keep every rule the user added. If the database was `(decide later)`, now cut `naming-rules.md` and `db-rules.md` down to the chosen database (section 4).
  3. Name any ✅ Done steps that the change may affect.
  4. Add Change History rows. Step 0 stays ✅ Done: this is an exception to rules §7. Then stop.
- Never recreate `docs/project.md`.
- If `docs/` already holds other files, leave them alone.

## 2. Look at the project first

Look before you ask, so you can suggest answers.

- **For the stack, look only in these manifest files:** `package.json`, `*.csproj`, `*.sln`, `pom.xml`, `build.gradle`, `requirements.txt`, `pyproject.toml`, `composer.json`, `components.json`. Find them with Glob (`**/*.csproj`, `**/pom.xml` and so on). For `package.json`, use `package.json` and `*/package.json`, and `*/*/package.json` only if those find nothing: `**/package.json` would also list every package inside `node_modules`. Glob can't skip folders, so ignore any result under `node_modules`, `bin`, `obj`, `dist`, `build`, `.git`, `venv`, `.venv` or `vendor`. Read them, or Grep them with the glob `**/{package.json,*.csproj,*.sln,pom.xml,build.gradle,requirements.txt,pyproject.toml,composer.json,components.json}`.
- **Never Grep the whole project** for database or package names: Grep prints the matching lines, and settings files hold passwords. For `prisma/schema.prisma`, Grep only the pattern `^\s*provider\s*=`, and don't Read the file.
- **Never open or search the secret files** listed in rules §5 (`.env*`, `appsettings*.json`, `web.config` and the others). If the manifests don't show the database, ask.

| Look for (in the manifest files) | It suggests |
|---|---|
| `*.csproj`, `*.sln` | .NET backend; `TargetFramework` gives the version |
| `package.json` with `express`, `@nestjs/core` or `fastify` | Node.js backend |
| `pom.xml`, `build.gradle` | Java (Spring) backend |
| `requirements.txt`, `pyproject.toml` with `django`, `fastapi` or `flask` | Python backend |
| `composer.json` with `laravel/framework` | PHP (Laravel) backend |
| `package.json` with `react`, `next`, `vue`, `@angular/core` or `svelte` | Frontend framework, and `vite` for the build tool |
| `Microsoft.EntityFrameworkCore.SqlServer`, `mssql`, `tedious` | SQL Server |
| `mongoose`, `mongodb`, `MongoDB.Driver` | MongoDB |
| `pg`, `Npgsql`, `psycopg` | PostgreSQL |
| `mysql2`, `MySql.Data`, `Pomelo.EntityFrameworkCore.MySql` | MySQL |
| The `provider` line of `prisma/schema.prisma` | The database |
| `@mui/material`, `antd`, `components.json` (shadcn/ui), `bootstrap`, `tailwindcss`, a Metronic folder | UI kit |
| `xunit`, `nunit`, `jest`, `vitest`, `@playwright/test`, `cypress` | Test tools |

- Note the folder of each part, such as `./frontend` and `./backend`.
- You may also read these files: they hold no secrets. Look only here, and don't look further:
  - `README.md` and `CLAUDE.md` in the project folder and in each part's folder (such as `frontend/README.md`)
  - theme files in the frontend's folder: `<frontend>/src/**/*[Tt]heme*.{ts,tsx,js,jsx,json,css,scss}` and `<frontend>/tailwind.config.*`
  - the components folder: `<frontend>/src/**/components/*` (look at the file names only)

  Note any rules in them (naming, colours, fonts). You'll mention them at the end, so the user can move them into `docs/standards/`.
- An empty or new project is fine: you'll just ask more.
- **Look for an SRS**, without asking anything yet: run the Glob patterns of `${CLAUDE_PLUGIN_ROOT}/shared/reading-documents.md` §1, items 3–4. Remember what you find for the end (section 5). Step 1 confirms it with the user.

## 3. Ask the user

Ask in the groups below, one group at a time. Each AskUserQuestion question uses the header shown in brackets.

- Put what you detected first, labelled "(found in project)". Keep at most 4 options: if the detected value isn't in the list, it replaces the last option.
- If detection already answered a question for certain, don't ask it; show it in the summary instead, where the user can change it. **For certain** means a manifest names it: a `TargetFramework`, a package such as `Microsoft.EntityFrameworkCore.SqlServer`, `react` with `vite`, or `@mui/material`.
- If that leaves groups B and C with 4 questions or fewer between them, ask them together in one AskUserQuestion call.
- If the user isn't sure (they type that in Other), recommend one option in one line, based on the rest of the stack and on what is free and common, for example "PostgreSQL: free, and works with every backend here". Then ask: **Use <it>** (recommended) / **Decide later**.

**Group A — in plain text, one message:**
1. The project's name. What the user typed after the command, if anything: "$ARGUMENTS". If that is empty, suggest the name from a README or a manifest, if one gives it.
2. In one line: what does the project do, and for whom?

**Group B — AskUserQuestion:**
1. [`Backend`] .NET / Node.js (Express) / Java (Spring) / Python
2. [`Database`] SQL Server / PostgreSQL / MySQL / MongoDB
3. [`Frontend`] React / Angular / Vue / Next.js
4. [`Devices`] "Which devices will people use the app on?" → **Desktop + mobile (usual)** ("Computers and phones.") / **Desktop only** ("Office computers only.") / **Mobile only** ("Phones only.")

**Group C — AskUserQuestion:**
1. [`UI kit`] "Which UI kit (ready-made buttons, forms and tables) will you use?" The options depend on the frontend:
   - React or Next.js: MUI / Ant Design / Tailwind + shadcn/ui
   - Angular: Angular Material / PrimeNG / Tailwind CSS
   - Vue: Vuetify / PrimeVue / Element Plus

   The user can type another kit, such as Metronic, in Other.
2. [`Locale`] "Which country's formats for money, phone numbers and dates?" One option per country, with its formats in the option's description:
   - **India**: ₹1,25,000.00 · +91 98765 43210 · 12-Dec-2026
   - **United States**: $125,000.00 · +1 (555) 123-4567 · 12/31/2026
   - **United Kingdom**: £125,000.00 · +44 7700 900123 · 31/12/2026

   Don't add your own "Other" option: the tool adds one, where the user types their country.

**Hosting:** don't ask. Write `(decide later)` in all three Hosting rows; step 9 asks. If the user mentions where they'll host, write it down.

**Group D — in plain text, one message:** "What's your name? You'll approve each step. Does anyone else need to approve the screens too, such as a teammate or the client? Give their names, or say 'only me'."

- Step approver = the user's name.
- Screen reviewers = the user, plus the names they give.

Pick the test tools yourself; the user can change them in the summary. Keep every test tool the project already uses (section 2) and add only what is missing: one for the backend (table below), one for browser tests, and, for a frontend with its own `package.json`, Vitest (or the Jest it already uses).

| Backend | Unit and API tests | Browser tests |
|---|---|---|
| .NET | xUnit | Playwright |
| Node.js | Vitest (Jest if the project already uses it) | Playwright |
| Java | JUnit 5 | Playwright |
| Python | pytest | Playwright |
| PHP | PHPUnit | Playwright |

## 4. Write the files

### `docs/project.md`

Fill in `${CLAUDE_SKILL_DIR}/templates/project.md`. Replace every `<...>`. Write `(decide later)` for anything not decided. The Step Progress table lists all 10 steps (0–9) exactly as in `conventions.md` §2: step 0 is 🔄 Working until the user approves it, and every other step is ⏳ Waiting.

### `docs/standards/`

Copy each file from `${CLAUDE_SKILL_DIR}/defaults/` into `docs/standards/`, adapted to the project:

| File | How to adapt it |
|---|---|
| `naming-rules.md` | Keep only the database section that matches the database (SQL or MongoDB), and only the code rows for the languages used. If the database is `(decide later)`, keep both database sections |
| `db-rules.md` | Keep only the matching database column in both tables (standard columns, and data types), and the MongoDB section only for MongoDB. If the database is `(decide later)`, keep every column and section |
| `api-rules.md` | Copy as it is |
| `code-rules.md` | Copy as it is. Step 7 asks the user to confirm the common folders before the first screen is built |
| `design-system.md` | Fill in the UI kit, the devices and the locale formats. Write `(decide in step 7)` for the Components folder and the Layout, unless the project already shows them. Leave the brand colours and fonts as `(decide in step 7)`, unless the project already has a theme file: then write what it uses and link it. Replace every other `<...>` |

- Replace `<date>` with today's date in every file.
- If a file already exists in `docs/standards/` and this run didn't create it, don't overwrite it. Ask (header `Standards`): **Keep your file** (recommended) / **Replace with sam's default**.
- For a locale other than India, change the formats in `design-system.md` to that country's money, phone and date formats.

## 5. Confirm and finish

**Self-check** (rules §6), and fix what it finds:

- [ ] No template blank is left in `docs/project.md` or in the `docs/standards/` files (`<date>`, `<name>`, `<e.g. …>`). The patterns inside the standards' rules, such as `<table>_id` or `Bearer <token>`, are not blanks: they stay.
- [ ] The Step Progress table lists all 10 steps (0–9) exactly as in `conventions.md` §2.
- [ ] Every file linked under "Standards" in `docs/project.md` exists.
- [ ] The People table names the step approver and the screen reviewers.

Then:

1. Show a short summary in plain words. For step 0 it replaces the list in rules §6, step 2:
   - The Stack table, with a few plain words for each technical item, for example "Backend (the server part): .NET 9 Web API" or "Test tools (programs that check the app by themselves): xUnit, Playwright". Mark what you found in the project "(found in project)".
   - The People.
   - The files of this step. Say that the standards files are rules for the developers: a step approver who isn't a developer can leave them to the developer.
   - Any existing rules you found (section 2) that the user may want to copy into `docs/standards/`.

   When this run only finished an earlier setup (section 1), you didn't look at the project: leave out the "(found in project)" labels and the existing rules.
2. Ask for approval exactly as rules §6 says, for step 0 (Setup).
3. On **Change something**: apply the change to `docs/project.md` and to the standards files this run created (rewrite them without asking). Then show the summary and ask again.
4. On **Approve**: update `docs/project.md` as rules §6 says.
5. Only after **Approve**, tell the user the next command, in one message (on **Not yet**, rules §6, step 5):
   - You found an SRS (section 2): "Next: `/sam:learn-domain`. I found `<path>`; I'll read it and learn how the business works."
   - You didn't: "Next: `/sam:learn-domain`. I didn't find an SRS (requirements document), so I'll ask you about the business. If you have one, put it anywhere in this project folder first, or type its path after the command."
