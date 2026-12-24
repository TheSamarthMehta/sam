---
name: status
description: Shows sam's progress in the current project — which steps are done, what is next, open questions, and later screens, bugs and change requests. Read-only. Use when the user asks where the project stands in sam, what the next sam step is, or types /sam:status.
allowed-tools: Read(${CLAUDE_PLUGIN_ROOT}/**), Read(/${CLAUDE_PLUGIN_ROOT}/**)
model: haiku
effort: low
---

# sam status

This skill is **read-only. Never create, change or delete any file.**

## Steps

1. Read `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md` for the formats.
2. If `docs/project.md` doesn't exist, or has no `## Step Progress` table, say: "sam isn't set up in this project yet. Run `/sam:init` to start." and stop.
3. Read `docs/project.md`: the project name, the Step Progress table and the People table.
4. Read whichever of these exist, and skip the rest without comment:
   - `docs/requirements/open-questions.md`: it has one table per section (General, then one per module). Count the questions in all its tables by status, and the ⏳ Pending ones by priority and by "Ask to" (group them by the "Ask to" value without its brackets: `Owner (Mr. Shah)` counts as `Owner`). Count the 🟠 Assumed ones as "assumed" and the ❌ Dropped ones as "dropped".
   - For a 🔄 Working step 1: the "How this file was made" table at the end of `docs/domain/overview.md`. For a 🔄 Working step 2: the "Read so far" and "Review" lines of `docs/requirements/srs-coverage.md`, and whether its "Step 1 check" table has rows. For a 🔄 Working step 3: the "Done so far" and "Review" lines of `docs/roles.md`. For a 🔄 Working step 4: the same lines of `docs/screens/_index.md`.
   - `docs/screens/_index.md`: count the screens by status.
   - the Bugs sections of the files in `docs/screens/`: count the open bugs by priority.
   - `docs/change-requests/_index.md`: count the change requests by status.
5. Look for problems (at most 5), and list them under "Needs attention":
   - A step is ✅ Done but its files are missing. Step 1 → `docs/domain/overview.md`; step 2 → `docs/requirements/modules.md`; step 3 → `docs/roles.md` and `docs/workflows/`; step 4 → `docs/screens/_index.md`; step 5 → `docs/database/_index.md`; step 6 → `docs/api/_index.md`.
   - One of those files exists while its step is still ⏳ Waiting. Use the same list. `docs/requirements/srs/` and `docs/requirements/open-questions.md` don't count: they can exist before step 2.
   - A step is ✅ Done while a step it needs isn't (see `conventions.md` §2).
   - A file listed in the Standards section of `docs/project.md` is missing.
   - 🔴 High questions are still ⏳ Pending while step 4 or later has started.
   - Questions are ✅ Answered, but their Answer has no "→ applied" note: "N answers aren't in the documents yet. Run the command of the step in 'Raised in' and choose **Add answers**."
   - A file in `docs/requirements/srs/` has no text copy next to it (no `<name>.extracted.md` and no `<name>.extracted/` folder) while step 1 or 2 is ✅ Done. Ignore `*.extracted.md` files, `*.old-*` files, the `samples/` folder (the business's papers) and the `.extracted/` and `.media/` folders: "A new SRS was added. Steps 1 and 2 must read it again: with sam 0.1.0 for now, or with 0.2's `/sam:init` once it is written."
6. Work out the next action: the first step that isn't ✅ Done. Give its command, and say:
   - ⏳ Waiting: "start it".
   - 🔄 Working, with its work finished but not approved (step 0: no `<...>` blanks are left in `docs/project.md`, and the standards files it lists exist; step 1: every row of "How this file was made" is ✅; step 2: "Read so far: All", the "Step 1 check" has rows, and the "Review" line is ✅; step 3: "Done so far: All" and the "Review" line is ✅ in `docs/roles.md`; step 4: the same in `docs/screens/_index.md`): "review and approve". Its line in the report says "waiting for your approval".
   - 🔄 Working otherwise: "continue it". Its line in the report says how far it got, for example "read §1–§3.1 (pages 1–8 of 16)", "interview: topics 1–3 done" or "permissions: ADM, BAT, FEE".
7. Show the report.

## Report format

Keep it short. Show all 10 steps (0–9). Change requests are not a step: they appear only in the counts below. Leave out any line whose information doesn't exist yet (no `docs/change-requests/_index.md`, no Bugs rows), and any count that is 0. The last line, about the model, is the one-line model note of rules §9: keep it as it is.

```
📋 <Project name> — sam progress

  ✅ 0  Setup                   10-Dec-2026
  ✅ 1  Domain knowledge        11-Dec-2026
  🔄 2  Requirements            read §1–§3.1 (pages 1–8 of 16)
  ⏳ 3  Users & workflows
  ⏳ 4  Screen list
  …
  ⏳ 9  Deployment

❓ Open questions: 12 pending (🔴 3 high · 🟡 6 medium · 🟢 3 low) · 2 assumed · 8 answered · 1 dropped
⏳ Waiting for: Owner 7 · Accounts 3 · CA 2
🖥️ Screens: 40 (🎉 5 done · 🔨 3 in dev · ✅ 4 approved · 🟡 8 mockup ready · 📝 20 draft)
🐞 Open bugs: 4 (🔴 1 high)
🔄 Change requests: 2 open

⚠️ Needs attention
  - …

👉 Next: /sam:build — build the next module

⚙️ Status is set to Haiku with low effort: it only reads files.
```
