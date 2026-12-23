# `/sam:mockup-screen` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `/sam:mockup-screen` to sam: for the screens the user picks, build the real screen on dummy data, have the user approve it together with its spec, then connect it to the real API in the same run, and release it as sam 0.2.0-alpha.4.

**Architecture:** A new skill (`skills/mockup-screen/SKILL.md`, Sonnet) and a new read-only reviewer agent (`agents/mockup-reviewer.md`, Sonnet). The skill reuses `/sam:build`'s sections for writing specs, common code and the server side (database, endpoints, tests), and adds Mock Mode (dummy answers in the one API client), approval by looking, and the real check. The shared rules, the conventions, the spec template, build and its reviewer learn the new status `🎨 Mockup ready` and the changed locked rule. A new docs test keeps sam's files in agreement.

**Tech Stack:** Claude Code plugin (markdown skills and agents with `model`/`effort` frontmatter, `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_SKILL_DIR}`), Python 3 standard-library `unittest` in `scripts/tests/`, `claude plugin validate --strict .`, headless `claude -p --plugin-dir` smoke runs, Git on the branch `feat/mockup-screen`.

**Spec:** `docs/superpowers/specs/2026-12-23-mockup-screen-design.md` (approved 23-Dec-2026). Read it with this plan: the tasks point to its sections (§5.2 … §5.8, §11) instead of repeating them.

## Global Constraints

- Version `0.2.0-alpha.4`, set in one place: `"version"` in `.claude-plugin/plugin.json` (CONTRIBUTING.md).
- New screen status, exact text: `🎨 Mockup ready`, between `📝 Spec written` and `✅ Spec approved`.
- The locked rule, exact text: "A screen's spec is approved before its server code is written; a mockup with dummy data may come first, and is approved together with its spec (step 3)". The words "before its code is written" must not remain in `shared/rules.md`, `PLAN.md` or `README.md`.
- Models: `mockup-screen` sonnet · high; `mockup-reviewer` sonnet · high; connecting is reviewed by the existing `build-reviewer` (opus · high), once per run.
- The model line, exact text: "⚙️ Mockups run on Sonnet with high effort: a screen from a clear spec. Connecting a screen to the API ends with the build reviewer on Opus."
- Approval: one AskUserQuestion with one question per screen (at most 4 screens per round), header = the screen ID, options **Approve** · **Change something** · **Not yet**.
- Other questions: header `Mock Mode` with **Set it up** / **I'll set it up myself**; header `Endpoint` with **Change it, and update those screens** / **Keep it, and change the mockup instead**.
- The refusal for server-made pages, exact text: "Mockups need a frontend that gets its data from the API. This project's pages are made on the server, so build its screens with `/sam:build`."
- sam's writing style: simple English, short sentences, tables rather than paragraphs (`shared/rules.md` §1). Agents start with `run_in_background: false`; reviewers get no model or effort.
- Files are UTF-8 with LF line endings and no BOM.
- Build's section numbers stay as they are (§1 Specs, §2 Approval, §3 Common code, §4 Each screen with items 1–6, §5 End of the module): the new skill points to them.
- Commits follow CONTRIBUTING.md (`type(scope): what changed`). Its list of scopes gets `rules` (Task 1; the history already uses it) and `mockup` (Task 3). Work stays on `feat/mockup-screen`; merging, tagging and pushing wait for the user's yes, after the try on StudentSync (Task 9).

## Review Focus

1. `/sam:build` meets a `🎨 Mockup ready` screen, or a `📝 Spec written` one with a sam 0.1 mockup: it must skip it (no spec rewrite, not in the module's approval, not built) and name it in its summary. Pinned in Task 4.
2. A run stops after **Approve** and before connecting: the next `/sam:mockup-screen` or `/sam:build` must connect the screen, without building it again or asking again. Pinned in Tasks 3 and 4.
3. A project whose pages are made on the server: a clear refusal, and no file written. Pinned in Task 3 (smoke run 3).
4. Dummy data reaching the normal build: both reviewers check it, and the try on StudentSync searches the build output. Pinned in Tasks 2, 4 and 8.
5. A mockup change to an endpoint that built screens use: asked first, and those screens brought in line in the same run. Pinned in Task 3.

---

### Task 1: The new status, the locked rule and the spec's Mockup part

**Files:**
- Modify: `shared/rules.md` (§2 rules 5 and 6, §3 locked rules)
- Modify: `shared/conventions.md` (§2, §5 Screens row, §8 row 14)
- Modify: `skills/build/templates/screen.md` (section 14)
- Modify: `CONTRIBUTING.md` (the scope `rules`)
- Create: `scripts/tests/test_plugin_docs.py`
- Modify: `scripts/tests/test_check_links.py`
- Commit as they are: `docs/superpowers/specs/2026-12-23-mockup-screen-design.md`, `docs/superpowers/plans/2026-12-23-mockup-screen.md`

**Interfaces:**
- Produces: the status `🎨 Mockup ready`. The spec's optional part `### Mockup`, with: Open it · Code · a states table `| State | Screenshots |` · Review · a rounds table `| Round | Date | Feedback | Kind | Status |` · an approval table `| Approved by | Date |` · Real check. Round Kinds: `Look only` · `What the screen does` · `Endpoint` · `Database`. Round Status: `⏳ Open` · `✅ Done`. In `test_plugin_docs.py`, the helpers `read(rel: str) -> str` and `frontmatter(rel: str) -> dict[str, str]`, used by every later task.

- [ ] **Step 1: Make the branch, and commit the design and this plan**

```bash
git switch -c feat/mockup-screen
git add -- docs/superpowers/specs/2026-12-23-mockup-screen-design.md docs/superpowers/plans/2026-12-23-mockup-screen.md
git commit -m "docs(plan): design and plan of /sam:mockup-screen"
```

- [ ] **Step 2: Write the failing docs tests** in `scripts/tests/test_plugin_docs.py`

```python
"""sam's own files must agree with each other: statuses, locked rules, agents and the version.

Run from the sam folder: python -m unittest discover -s scripts/tests
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as handle:
        return handle.read()


def frontmatter(rel):
    """The `key: value` lines between the first two `---` lines."""
    block = re.match(r"---\n(.*?)\n---\n", read(rel), re.S).group(1)
    return dict(line.split(": ", 1) for line in block.splitlines() if ": " in line)


class FormatsTest(unittest.TestCase):
    def test_the_locked_rule_lets_a_mockup_come_first(self):
        rules = read("shared/rules.md")
        self.assertIn("A screen's spec is approved before its server code is written; "
                      "a mockup with dummy data may come first, and is approved together with its spec", rules)
        self.assertNotIn("before its code is written", rules)

    def test_mockup_ready_is_a_screen_status(self):
        conventions = read("shared/conventions.md")
        self.assertIn("🎨 Mockup ready", conventions)
        self.assertIn("### Mockup", conventions)

    def test_the_spec_template_has_a_mockup_part(self):
        template = read("skills/build/templates/screen.md")
        for line in ("### Mockup", "| State | Screenshots |", "| Round | Date | Feedback | Kind | Status |",
                     "| Approved by | Date |", "Real check"):
            self.assertIn(line, template)

    def test_text_files_use_lf_without_bom(self):
        for folder, dirs, files in os.walk(ROOT):
            # sam's own files: skip hidden folders (.git, scratch folders of tools), but not .claude-plugin
            dirs[:] = [d for d in dirs if d == ".claude-plugin" or not (d.startswith(".") or d == "__pycache__")]
            for name in files:
                if name.endswith((".md", ".json", ".py")):
                    path = os.path.join(folder, name)
                    with open(path, "rb") as handle:
                        data = handle.read()
                    self.assertNotIn(b"\r\n", data, path)
                    self.assertFalse(data.startswith(b"\xef\xbb\xbf"), path)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 3: Run them, and see 3 fail**

Run: `python -m unittest discover -s scripts/tests -p "test_plugin_docs.py" -v`
Expected: FAIL in `test_the_locked_rule_lets_a_mockup_come_first`, `test_mockup_ready_is_a_screen_status` and `test_the_spec_template_has_a_mockup_part`; `test_text_files_use_lf_without_bom` passes.

- [ ] **Step 4: Add two tests to `scripts/tests/test_check_links.py`**, after `test_the_index_row_must_match_the_file`

```python
    def test_a_mockup_waiting_for_approval_passes(self):
        """sam 0.2.0-alpha.4: 🎨 Mockup ready, in the screen list and in the spec."""
        self.project()
        self.screens(rows=LIST_ROW.replace("📝 Draft", "🎨 Mockup ready") + RULES_ROW,
                     files={self.LIST: self.list_screen(status="🎨 Mockup ready"),
                            self.RULES: self.rules_screen()})
        self.assertEqual(self.problems(), [])

    def test_a_mockup_status_must_match_its_spec(self):
        self.project()
        self.screens(rows=LIST_ROW.replace("📝 Draft", "🎨 Mockup ready") + RULES_ROW)
        self.assertEqual(self.problems(), [
            ("SCREEN", "SCR-FEE-01: this row and its file (screens/%s:1) differ in Status" % self.LIST)])
```

- [ ] **Step 5: Run them, and see them pass**

Run: `python -m unittest discover -s scripts/tests -p "test_check_links.py" -k mockup -v`
Expected: 2 tests, OK. `check_links.py` compares the status words of the row and of the spec, so it needs no change: these tests pin that behaviour.

- [ ] **Step 6: Edit the four files**

- `shared/rules.md` §3: the locked rule becomes the exact text in Global Constraints. §2 rule 5: add `mockup-reviewer` (for mockups) to the second agents it names. §2 rule 6: after "build builds only approved specs", add that a mockup made by `/sam:mockup-screen` is approved together with its spec, before any server code is written.
- `shared/conventions.md` §2: one bullet under the steps table: `/sam:mockup-screen` is part of step 3 and has no row of its own; for the screens the user picks, it builds a mockup with dummy data first and connects it after approval. §5 Screens row: add `🎨 Mockup ready` with its meaning (design §5.8): after `📝 Spec written` (or `✅ Spec approved`), and its approval sets `✅ Spec approved`. §8 row 14: name the optional `### Mockup` part and what it holds.
- `skills/build/templates/screen.md`: after the Build Record table, the optional `### Mockup` part with the items in Interfaces, each with a `<...>` example, starting with the line "<Only for a screen made with `/sam:mockup-screen`; leave this part out otherwise.>".
- `CONTRIBUTING.md`: `rules` (sam's shared rules and formats) in the list of scopes.

- [ ] **Step 7: Run all the tests and the plugin check**

Run: `python -m unittest discover -s scripts/tests`
Expected: `Ran 99 tests` and `OK`.
Run: `claude plugin validate --strict .`
Expected: `✔ Validation passed` (the ICON_MISSING warning is known and doesn't fail it).

- [ ] **Step 8: Commit**

```bash
git add -- shared/rules.md shared/conventions.md skills/build/templates/screen.md CONTRIBUTING.md scripts/tests/test_plugin_docs.py scripts/tests/test_check_links.py
git commit -m "docs(rules): add the Mockup ready status and let a mockup come first"
```

### Task 2: The mockup reviewer agent

**Files:**
- Create: `agents/mockup-reviewer.md`
- Modify: `scripts/tests/test_plugin_docs.py`

**Interfaces:**
- Consumes: `🎨 Mockup ready` and the `### Mockup` part (Task 1).
- Produces: the agent `sam:mockup-reviewer`. The message that starts it gives: the project folder, sam's folder, the screen IDs, their spec files, `docs/api/shared.md`, the files built or changed for the mockups (screen code, dummy data, Mock Mode files) and the screens' `desktop/` and `mobile/` folders. It returns lines `❌ Must fix | <file>:<line> | <what is wrong> | <the spec line or rule it breaks>`, `⚠️ Client decision | <spec> | <what the spec leaves open>`, `💡 Could improve | <file> | <what>`, then the count line "N must fix, N client decisions, N could improve", and last "Reviewed on <model name>".

- [ ] **Step 1: Write the failing tests** (append to `scripts/tests/test_plugin_docs.py`, above `if __name__`)

```python
class MockupReviewerTest(unittest.TestCase):
    AGENT = "agents/mockup-reviewer.md"

    def test_it_is_a_read_only_sonnet_agent(self):
        meta = frontmatter(self.AGENT)
        self.assertEqual((meta["name"], meta["model"], meta["effort"], meta["tools"]),
                         ("mockup-reviewer", "sonnet", "high", "Read, Grep, Glob"))

    def test_it_reports_like_the_build_reviewer(self):
        text = read(self.AGENT)
        for mark in ("❌ Must fix |", "⚠️ Client decision |", "💡 Could improve |", "Reviewed on <model name>"):
            self.assertIn(mark, text)
        self.assertIn("normal build", text)
```

- [ ] **Step 2: Run them, and see them fail**

Run: `python -m unittest discover -s scripts/tests -p "test_plugin_docs.py" -k MockupReviewer -v`
Expected: 2 errors, `FileNotFoundError` for `agents/mockup-reviewer.md`.

- [ ] **Step 3: Write `agents/mockup-reviewer.md`**

Frontmatter: `name: mockup-reviewer`; a description saying it reviews the mockups of sam step 3 (`/sam:mockup-screen`) against their specs, reports what is wrong, missing or invented, is read-only, and is started by the mockup-screen skill before the approval; `tools: Read, Grep, Glob`; `model: sonnet`; `effort: high`. Body shaped like `agents/build-reviewer.md`: an opening (it never changes a file and never asks the user), "What the message gives you" (Interfaces), "Read" (`<sam folder>/shared/conventions.md`, `docs/project.md`, `docs/standards/`, the specs, the listed files and the screenshots, never the secret files of `rules.md` §6), "Check" (design §5.5 items 1–6, item 4 naming the normal build), and "Report" (Interfaces).

- [ ] **Step 4: Run the tests and the plugin check**

Run: `python -m unittest discover -s scripts/tests`
Expected: `Ran 101 tests` and `OK`.
Run: `claude plugin validate --strict .`
Expected: `✔ Validation passed`.

- [ ] **Step 5: Commit**

```bash
git add -- agents/mockup-reviewer.md scripts/tests/test_plugin_docs.py
git commit -m "feat(agents): add the mockup reviewer"
```

### Task 3: The `/sam:mockup-screen` skill

**Files:**
- Create: `skills/mockup-screen/SKILL.md`
- Modify: `CONTRIBUTING.md` (the scope `mockup`)
- Modify: `scripts/tests/test_plugin_docs.py`

**Interfaces:**
- Consumes: Task 1's status and Mockup part; Task 2's agent and its inputs; build's §1 (Specs), §3 (Common code), §4 items 1–4 and 6, and §5 item 3; `shared/running-again.md`, `answering-questions.md`, `writing-questions.md`; `rules.md` §5, §6, §7 and §9.
- Produces: the skill's sections, in this order: `## Before you start` · `## 1. Mock Mode` · `## 2. Each mockup` · `## 3. The check by a second agent` · `## 4. Approval` · `## 5. Connecting it to the API` · `## Running again`. Build (Task 4) points to "`/sam:mockup-screen` §5" for connecting.

- [ ] **Step 1: Write the failing tests** (append to `scripts/tests/test_plugin_docs.py`)

```python
class MockupScreenSkillTest(unittest.TestCase):
    SKILL = "skills/mockup-screen/SKILL.md"

    def test_its_frontmatter(self):
        meta = frontmatter(self.SKILL)
        self.assertEqual((meta["name"], meta["model"], meta["effort"], meta["disable-model-invocation"]),
                         ("mockup-screen", "sonnet", "high", "true"))
        self.assertIn("argument-hint", meta)

    def test_its_fixed_words(self):
        text = read(self.SKILL)
        for words in (
                "⚙️ Mockups run on Sonnet with high effort: a screen from a clear spec. "
                "Connecting a screen to the API ends with the build reviewer on Opus.",
                "Mockups need a frontend that gets its data from the API. This project's pages are made "
                "on the server, so build its screens with `/sam:build`.",
                "header `Mock Mode`", "**Set it up**", "**I'll set it up myself**",
                "header `Endpoint`", "**Change it, and update those screens**",
                "**Keep it, and change the mockup instead**",
                "**Approve**", "**Change something**", "**Not yet**",
                "sam:mockup-reviewer", "sam:build-reviewer", "run_in_background: false"):
            self.assertIn(words, text)

    def test_it_knows_every_screen_status(self):
        text = read(self.SKILL)
        for status in ("📋 Listed", "📝 Spec written", "🎨 Mockup ready", "✅ Spec approved",
                       "🔨 Building", "🎉 Done", "✏️ Spec changed", "⏸️ Later"):
            self.assertIn(status, text)

    def test_a_run_cut_off_after_approval_connects_next_time(self):
        self.assertIn("with an approved mockup, not connected yet", read(self.SKILL))

    def test_its_sections(self):
        text = read(self.SKILL)
        for heading in ("## Before you start", "## 1. Mock Mode", "## 2. Each mockup",
                        "## 3. The check by a second agent", "## 4. Approval",
                        "## 5. Connecting it to the API", "## Running again"):
            self.assertIn("\n" + heading + "\n", text)

    def test_contributing_knows_its_scope(self):
        contributing = read("CONTRIBUTING.md")
        for scope in ("`rules`", "`mockup`"):
            self.assertIn(scope, contributing)
```

- [ ] **Step 2: Run them, and see them fail**

Run: `python -m unittest discover -s scripts/tests -p "test_plugin_docs.py" -k MockupScreenSkill -v`
Expected: 5 errors (`FileNotFoundError` for `skills/mockup-screen/SKILL.md`) and 1 failure (`` `mockup` `` is not in CONTRIBUTING.md yet).

- [ ] **Step 3: Write the frontmatter** of `skills/mockup-screen/SKILL.md`

Keys and values: `name: mockup-screen`, `disable-model-invocation: true`, `argument-hint: "<SCREEN ID> [SCREEN ID …] [what to change] [answers such as Q-03: (b)]"`, `model: sonnet`, `effort: high`, and a `description` in build's style: part of step 3; for the screens you pick, a real screen on dummy data first, checked by a second agent, approved together with its spec, then connected to the real API in the same run; "Use after /sam:db, as /sam:mockup-screen <SCREEN ID> [<SCREEN ID> …] [what to change] [answers such as Q-03: (b)]".

- [ ] **Step 4: Write the body**, one section per Interfaces heading, from the design

- `# Step 3: Mockups first, for the screens you pick`, then a one-paragraph goal (design §1).
- `## Before you start` ← design §5.1 and §5.2: the check order (`rules.md` §5 items 1–3, step 2 ✅ Done, then the frontend check with the exact refusal), reading like build's items 2–3, the argument (`$ARGUMENTS`) as design §5.1 gives it, all 10 rows of the status table, step 3 → 🔄 Working, and the exact model line. With no screen ID (a call made in this plan): name the screens that wait for a look (🎨 Mockup ready) or for connecting, give the command's form, and stop. Then "Save as you go": the "how far" record is the screen's status plus its `### Mockup` part, saved in the order of `rules.md` §7.
- `## 1. Mock Mode` ← design §5.3: the 5 rules; a project without Mock Mode (build §3's frontend half first if `code-rules.md` still says "(decide in the first `/sam:build`)", then the `Mock Mode` question, then the "Sample data" row in `code-rules.md`); a project that has it (add each screen's answers and states there).
- `## 2. Each mockup` ← design §5.4 items 1–7.
- `## 3. The check by a second agent` ← design §5.5: start `sam:mockup-reviewer` with `run_in_background: false` and no model or effort, once per run, with Task 2's inputs; fix every ❌; a ⚠️ becomes a question (`writing-questions.md`); write the result into each screen's Mockup part.
- `## 4. Approval` ← design §5.6 items 1–6: the summary (at most 8 lines), the question per screen (Global Constraints), the team, **Change something** with its kinds table and the `Endpoint` question, the exact **Not yet** message, and what **Approve** records (including Module Approvals).
- `## 5. Connecting it to the API` ← design §5.7: "When it can connect" (wait for the login and roles module; the state "✅ Spec approved, with an approved mockup, not connected yet"), then items 1–9 with the real check as item 5.
- `## Running again` ← the status table says what to do; read `running-again.md` and `answering-questions.md` when `rules.md` §11 says.
- `CONTRIBUTING.md`: `mockup` (the mockup-screen skill) in the list of scopes.

- [ ] **Step 5: Run the tests and the plugin check**

Run: `python -m unittest discover -s scripts/tests`
Expected: `Ran 107 tests` and `OK`.
Run: `claude plugin validate --strict .`
Expected: `✔ Validation passed`.

- [ ] **Step 6: Smoke runs** (headless, a little usage each)

Make 3 folders in the session scratchpad, and in each run, from Git Bash:

```bash
MSYS_NO_PATHCONV=1 claude -p --plugin-dir "D:/Samarth Mehta/Darshan University/Semester-8/sam" --model sonnet "/sam:mockup-screen SCR-ABC-01"
```

1. An empty folder. Expected: the output contains "sam isn't set up here yet. Run `/sam:init` first."
2. A folder with `docs/project.md` as below. Expected: "This step needs step 2 (Database) to be approved first. Run `/sam:db` to finish it."
3. The same, with step 2's row `| 2 | Database | `/sam:db` | ✅ Done | 23-Dec-2026 | Asha |` and a stack whose pages are made on the server: `| Backend | ASP.NET Core 8 |`, `| Database | SQL Server |`, `| Frontend | Razor Pages: the server makes the pages |`. Expected: "Mockups need a frontend that gets its data from the API."

In each folder, list the files before and after: nothing is created or changed. If `/sam:mockup-screen` is unknown, the installed `sam@sam` is hiding the folder's copy: run `claude plugin disable sam@sam`, repeat, then `claude plugin enable sam@sam`.

```markdown
# Project: Smoke Test

> Steps 1–3 · Last updated: 23-Dec-2026

## Stack
| Item | Value |
|------|-------|
| Backend | Node.js + Express |
| Database | MongoDB |
| Frontend | React + Vite |

## Step Progress
| # | Step | Command | Status | Approved on | Approved by |
|---|------|---------|--------|-------------|-------------|
| 1 | Setup and understanding | `/sam:init` | ✅ Done | 23-Dec-2026 | Asha |
| 2 | Database | `/sam:db` | 🔄 Working | — | — |
| 3 | Build | `/sam:build` | ⏳ Waiting | — | — |
```

- [ ] **Step 7: Commit**

```bash
git add -- skills/mockup-screen/SKILL.md CONTRIBUTING.md scripts/tests/test_plugin_docs.py
git commit -m "feat(mockup): add /sam:mockup-screen"
```

### Task 4: `/sam:build` and its reviewer respect mockups

**Files:**
- Modify: `skills/build/SKILL.md`
- Modify: `agents/build-reviewer.md`
- Modify: `scripts/tests/test_plugin_docs.py`

**Interfaces:**
- Consumes: `/sam:mockup-screen` §5 (Task 3) and `🎨 Mockup ready` (Task 1).

- [ ] **Step 1: Write the failing tests** (append to `scripts/tests/test_plugin_docs.py`)

```python
class BuildRespectsMockupsTest(unittest.TestCase):
    def test_build_skips_waiting_mockups_and_connects_approved_ones(self):
        build = read("skills/build/SKILL.md")
        for words in ("🎨 Mockup ready", "`/sam:mockup-screen` §5", "`/sam:mockup-screen <screen ID>`"):
            self.assertIn(words, build)
        self.assertNotIn("switch its data from mock to the real endpoints", build)
        for heading in ("## 1. Specs", "## 2. Approval", "## 3. Common code", "## 4. Each screen",
                        "## 5. End of the module"):
            self.assertIn(heading, build)

    def test_build_reviewer_checks_the_dummy_data(self):
        reviewer = read("agents/build-reviewer.md")
        self.assertIn("Mock Mode", reviewer)
        self.assertIn("normal build", reviewer)
```

- [ ] **Step 2: Run them, and see them fail**

Run: `python -m unittest discover -s scripts/tests -p "test_plugin_docs.py" -k BuildRespectsMockups -v`
Expected: 2 failures (`🎨 Mockup ready` not found in build; `Mock Mode` not found in the reviewer).

- [ ] **Step 3: Edit `skills/build/SKILL.md`** (no section is renumbered)

- "Before you start", item 4, after "A screen that is ⏸️ Later is skipped …": a screen that is `🎨 Mockup ready`, or `📝 Spec written` with a sam 0.1 mockup in its Build Record, waits for `/sam:mockup-screen`: build doesn't rewrite or approve its spec, and doesn't build it. A screen whose spec is ✅ approved with an approved mockup is connected as `/sam:mockup-screen` §5 says.
- §2: screens waiting for a mockup don't count in "every spec of the module is already ✅ Spec approved".
- §4 item 3: replace "A screen built as a mockup in sam 0.1 is finished, not built again: switch its data from mock to the real endpoints." with: a screen with an approved mockup isn't built again: it is connected as `/sam:mockup-screen` §5 says (its server side, its tests and the real check).
- §5 item 4: the summary also names the screens waiting for a mockup, each with `/sam:mockup-screen <screen ID>`.

- [ ] **Step 4: Edit `agents/build-reviewer.md`** check 7: add that in a project with Mock Mode, the normal build holds no dummy data, and a connected screen's dummy data still matches its spec's examples.

- [ ] **Step 5: Run the tests and the plugin check**

Run: `python -m unittest discover -s scripts/tests`
Expected: `Ran 109 tests` and `OK`.
Run: `claude plugin validate --strict .`
Expected: `✔ Validation passed`.

- [ ] **Step 6: Commit**

```bash
git add -- skills/build/SKILL.md agents/build-reviewer.md scripts/tests/test_plugin_docs.py
git commit -m "feat(build): skip mockups waiting for approval and connect approved ones"
```

### Task 5: The default standards and the 0.1 upgrade note

**Files:**
- Modify: `skills/init/defaults/code-rules.md`
- Modify: `skills/init/defaults/design-system.md`
- Modify: `shared/upgrading-from-0.1.md`
- Modify: `scripts/tests/test_plugin_docs.py`

- [ ] **Step 1: Write the failing tests** (append to `scripts/tests/test_plugin_docs.py`)

```python
class DefaultsTest(unittest.TestCase):
    def test_code_rules_have_a_sample_data_row(self):
        self.assertIn("| Sample data |", read("skills/init/defaults/code-rules.md"))

    def test_design_levels_mention_mockups(self):
        self.assertIn("`/sam:mockup-screen`", read("skills/init/defaults/design-system.md"))

    def test_old_mockups_are_approved_by_looking(self):
        text = read("shared/upgrading-from-0.1.md")
        self.assertIn("🎨 Mockup ready", text)
        self.assertIn("`/sam:mockup-screen`", text)
```

- [ ] **Step 2: Run them, and see 3 fail**

Run: `python -m unittest discover -s scripts/tests -p "test_plugin_docs.py" -k Defaults -v`
Expected: 3 failures.

- [ ] **Step 3: Edit the three files**

- `code-rules.md` §1 table (Kind of common code · Examples · Folder): a new row after Types. Kind: `Sample data`. Examples: "Mock Mode's dummy answers, shaped like the API's, and its states panel; never in the normal build". Folder, in the design's words: "(only for `/sam:mockup-screen`: decided on the first mockup)". The API calls row's Examples add "and the Mock Mode switch, in a project with mockups".
- `design-system.md`, under the Design levels table: "A mockup (`/sam:mockup-screen`) shows the states of its screen's design level, and gets screenshots on desktop and mobile at every level."
- `upgrading-from-0.1.md` §2, the bullet "Screens built as mockups in 0.1 …", for both cases. A 0.1 mockup whose spec is approved is connected, not built again (by `/sam:build` at its module, or by `/sam:mockup-screen`). One whose spec isn't approved is treated as `🎨 Mockup ready`: the user approves it by looking at it, with `/sam:mockup-screen`, which then connects it. Keep the bullet's sentence about where the design notes and the mockup's notes go.

- [ ] **Step 4: Run the tests**

Run: `python -m unittest discover -s scripts/tests`
Expected: `Ran 112 tests` and `OK`.

- [ ] **Step 5: Commit**

```bash
git add -- skills/init/defaults/code-rules.md skills/init/defaults/design-system.md shared/upgrading-from-0.1.md scripts/tests/test_plugin_docs.py
git commit -m "docs(init): give the defaults Mock Mode's sample data"
```

### Task 6: PLAN, README and the changelog

**Files:**
- Modify: `PLAN.md`, `README.md`, `CHANGELOG.md`
- Modify: `scripts/tests/test_plugin_docs.py`

- [ ] **Step 1: Write the failing tests** (append to `scripts/tests/test_plugin_docs.py`)

```python
class PlanAndReadmeTest(unittest.TestCase):
    def test_the_locked_rule_agrees(self):
        for rel in ("PLAN.md", "README.md"):
            text = read(rel)
            self.assertIn("before its server code is written", text, rel)
            self.assertNotIn("before its code is written", text, rel)

    def test_the_new_command_is_described(self):
        for rel in ("PLAN.md", "README.md", "CHANGELOG.md"):
            self.assertIn("/sam:mockup-screen", read(rel), rel)
        plan = read("PLAN.md")
        for words in ("mockup-screen/", "mockup-reviewer.md", "🎨 Mockup ready", "#### Mockups first"):
            self.assertIn(words, plan)
```

- [ ] **Step 2: Run them, and see 2 fail**

Run: `python -m unittest discover -s scripts/tests -p "test_plugin_docs.py" -k PlanAndReadme -v`
Expected: 2 failures.

- [ ] **Step 3: Edit the three files**

- `PLAN.md`: §1, a row in the commands table for `/sam:mockup-screen` (any time in step 3; "For the screens you pick: a mockup with dummy data first, approved by looking, then connected"; you approve once per screen), and "Not now" no longer lists mockups or screen review rounds. §3, a row in the models table (Sonnet · high; its reviewer `mockup-reviewer`, Sonnet · high; connecting reviewed by `build-reviewer`, Opus). §4.3, a new subsection `#### Mockups first, for the screens you pick`, 5–8 lines pointing to the design doc and the skill. §6, `🎨 Mockup ready` in the status flow. §8, the locked rule text. §9, `skills/mockup-screen/SKILL.md` and `agents/mockup-reviewer.md` in the tree. §10, "Later, only if needed" no longer lists mockups (the alpha.4 line is added in Task 9).
- `README.md`: a row in "How it works"; under "Building screens", a short "Mockups first" part (the command, what happens, how to open the mockup); in "Customizing", "approving a spec before its server code is written (a mockup may come first)"; in "Models", mockups on Sonnet.
- `CHANGELOG.md`, under `## [Unreleased]`: Added (`/sam:mockup-screen`, the `mockup-reviewer` agent, `🎨 Mockup ready`, the Mock Mode rules and its first setup, the real check) and Changed (the locked rule; build skips waiting mockups and connects approved ones; build-reviewer; the defaults; the 0.1 upgrade), and a note that `/sam:status`, still 0.1's, doesn't show `🎨 Mockup ready` yet.

- [ ] **Step 4: Run the tests and the plugin check**

Run: `python -m unittest discover -s scripts/tests`
Expected: `Ran 114 tests` and `OK`.
Run: `claude plugin validate --strict .`
Expected: `✔ Validation passed`.

- [ ] **Step 5: Commit**

```bash
git add -- PLAN.md README.md CHANGELOG.md scripts/tests/test_plugin_docs.py
git commit -m "docs(plan): describe /sam:mockup-screen in the plan and the readme"
```

### Task 7: A second agent reviews the whole branch

**Files:** only what the review finds.

- [ ] **Step 1: Start the review.** A fresh, read-only reviewer on Opus (`superpowers:requesting-code-review`), given the design, this plan, `git diff main...feat/mockup-screen` and sam's folder. It checks:
  - the skill and the agent against the design (§5.1–5.8, and the calls in §11);
  - that build and the skill agree on every status, on "✅ Spec approved, with an approved mockup, not connected yet", and on who connects a screen;
  - each line of the Review Focus above;
  - sam's own rules for its files: simple English (`rules.md` §1), at most 4 questions per round, agents in the foreground, files that may hold secrets never opened;
  - one run walked through on paper: StudentSync's SCR-PRV-02 (a sam 0.1 mockup whose spec is `📝 Spec written`), from the command to `🎉 Done`.

  It reports each problem as ❌, ⚠️ or 💡, with its file and line.
- [ ] **Step 2: Fix** every ❌, and each ⚠️ you agree with (`superpowers:receiving-code-review`), one commit per fix: `fix(<scope>): …`.
- [ ] **Step 3: Run all the tests and the plugin check**

Run: `python -m unittest discover -s scripts/tests`
Expected: `Ran 114 tests` (more if a fix added one) and `OK`.
Run: `claude plugin validate --strict .`
Expected: `✔ Validation passed`.

### Task 8: Try it on StudentSync, with the user, before the release

The user approves the mockups, so the user runs the commands, in a terminal (the VS Code panel can't load a plugin from a folder). The executor checks the results and fixes sam on the branch.

- [ ] **Step 1: Get ready**
  - `git status` in `StudentSync.UI` and `StudentSync.API`: nothing uncommitted. Ask the user whether to make a branch for the try in each.
  - Tell the user what it will use: for each screen, one Sonnet run (mockup, approval, connecting), one Sonnet review and one Opus review. The user picks two screens: one sam 0.1 mockup (SCR-PRV-02, SCR-TSK-01 or SCR-DSH-01; SCR-PRV-02 is the smallest) and one small `📝 Spec written` screen.
- [ ] **Step 2: The 0.1 mockup (the 🎨 path).** In a terminal in the StudentSync folder: `claude --plugin-dir "D:/Samarth Mehta/Darshan University/Semester-8/sam" --model sonnet`, then `/sam:mockup-screen <its ID>`. The user looks with `npm run dev:mock` (in `StudentSync.UI`). Before **Approve**, commit `StudentSync.UI` on the try branch (the user, or the executor when asked), so that `git diff HEAD` shows afterwards what connecting changed. If `/sam:mockup-screen` is unknown, the installed `sam@sam` hides the folder's copy: `claude plugin disable sam@sam` for the try, and `claude plugin enable sam@sam` after it.
- [ ] **Step 3: The new screen**, the same way: spec, mockup, approval, connecting.
- [ ] **Step 4: Check each screen**
  - `🎉 Done` in its spec and in the screen list. Its `### Mockup` part holds the states, the review, the approval and the real check for each role; its Build Record holds the build reviewer's result.
  - `python "D:/Samarth Mehta/Darshan University/Semester-8/sam/scripts/check_links.py" docs`, run in StudentSync: no problems.
  - `npm test` in `StudentSync.API`: all pass.
  - In `StudentSync.UI`: `npm run build`, then `grep -rlE "never-answers|Mock Mode has no answer|asha\.patel@darshan\.ac\.in" dist` (strings that only `src/mocks/` holds). Expected: no output.
  - `git diff HEAD -- src ':!src/mocks'` in `StudentSync.UI`: empty, or only differences that the real check found and the spec settled (named in the Build Record).
- [ ] **Step 5: Fix in sam**, on the branch, what went wrong: each fix with a docs test where one can pin it, then all the tests and the plugin check, and a commit `fix(<scope>): …`. A fix too big for this release becomes a known limit in CHANGELOG's Unreleased section, after asking the user.

### Task 9: Release 0.2.0-alpha.4, after the user's yes

**Files:**
- Modify: `scripts/tests/test_plugin_docs.py` (on the branch)
- Modify on `main`, after the merge: `.claude-plugin/plugin.json`, `CHANGELOG.md`, `PLAN.md` (header and §10), `README.md` (Status line, Install)

- [ ] **Step 1: Write the version test** (append to `scripts/tests/test_plugin_docs.py`, and add `import json` to its imports)

```python
class VersionTest(unittest.TestCase):
    def test_the_version_agrees_everywhere(self):
        version = json.loads(read(".claude-plugin/plugin.json"))["version"]
        self.assertIn("Version %s:" % version, read("PLAN.md")[:600])
        readme = read("README.md")
        for words in ("**Status: %s," % version, "(now %s)" % version, "`v%s`" % version):
            self.assertIn(words, readme)
        self.assertRegex(read("CHANGELOG.md"), r"\n## \[%s\] — \d{4}-\d{2}-\d{2}\n" % re.escape(version))
```

- [ ] **Step 2: Run it, and see it pass** (every file still says 0.2.0-alpha.3)

Run: `python -m unittest discover -s scripts/tests -p "test_plugin_docs.py" -k Version -v`
Expected: 1 test, OK.

- [ ] **Step 3: Commit it on the branch**

```bash
git add -- scripts/tests/test_plugin_docs.py
git commit -m "test(scripts): check that the version agrees everywhere"
```

- [ ] **Step 4: Ask the user.** First a summary of the try (at most 8 lines) and the list of files changed on the branch, each with why. Then AskUserQuestion, header `Release`: "Merge feat/mockup-screen into main and release sam 0.2.0-alpha.4 (commit, tag, push to GitHub)?" Go on only after a yes.

- [ ] **Step 5: Merge, and set the version**

```bash
git switch main
git merge --no-ff feat/mockup-screen -m "Merge feat/mockup-screen"
```

Set `"version": "0.2.0-alpha.4"` in `.claude-plugin/plugin.json`, and in its description name the optional mockups (`mockup-screen`).

- [ ] **Step 6: Run the version test, and see it fail**

Run: `python -m unittest discover -s scripts/tests -p "test_plugin_docs.py" -k Version -v`
Expected: FAIL (`Version 0.2.0-alpha.4:` not found in PLAN.md).

- [ ] **Step 7: Update the other files**, as CONTRIBUTING.md "Releasing" says

- `CHANGELOG.md`: `## [Unreleased]` becomes `## [0.2.0-alpha.4] — <today, YYYY-MM-DD>` under a new, empty `## [Unreleased]`; at the bottom, `[Unreleased]` compares from `v0.2.0-alpha.4`, and a new line `[0.2.0-alpha.4]: https://github.com/TheSamarthMehta/sam/compare/v0.2.0-alpha.3...v0.2.0-alpha.4`.
- `PLAN.md`: the header line `> Last updated: <DD-Mon-YYYY> · Version 0.2.0-alpha.4: …`, and in §10 a ticked line for 0.2.0-alpha.4 (`/sam:mockup-screen` with its reviewer).
- `README.md`: the Status line `> **Status: 0.2.0-alpha.4, …` (naming `/sam:mockup-screen` as new and not yet tried on a real project), "(now 0.2.0-alpha.4)", and `` `v0.2.0-alpha.4` `` in the list of tags.

- [ ] **Step 8: Run all the tests and the plugin check**

Run: `python -m unittest discover -s scripts/tests`
Expected: `Ran 115 tests` (more if Tasks 7–8 added some) and `OK`.
Run: `claude plugin validate --strict .`
Expected: `✔ Validation passed`.

- [ ] **Step 9: Commit, tag and push**

```bash
git add -- .claude-plugin/plugin.json CHANGELOG.md PLAN.md README.md
git commit -m "chore(release): 0.2.0-alpha.4"
git tag -a v0.2.0-alpha.4 -m "sam 0.2.0-alpha.4"
git push origin main v0.2.0-alpha.4
```

- [ ] **Step 10: Update the installed plugin**

Run: `claude plugin marketplace update sam`, then `claude plugin update sam@sam`.
Expected: `claude plugin list` shows `sam@sam` with `Version: 0.2.0-alpha.4`. Tell the user to start a new chat in the StudentSync window.
