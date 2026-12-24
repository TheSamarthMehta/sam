"""sam's own files must agree with each other: statuses, locked rules, agents and the version.

Run from the sam folder: python -m unittest discover -s scripts/tests
"""
import glob
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = "skills/build/SKILL.md"
MOCKUP = "skills/mockup-screen/SKILL.md"
REVIEWERS = ("agents/mockup-reviewer.md", "agents/build-reviewer.md")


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

    def test_the_locked_rule_is_the_same_line(self):
        for rel in ("shared/rules.md", "PLAN.md"):
            self.assertIn("- A screen's spec is approved before its server code is written; a mockup with dummy data "
                          "may come first, and is approved together with its spec (step 3)\n", read(rel), rel)

    def test_mockup_ready_sits_between_written_and_approved(self):
        for rel in ("shared/conventions.md", "PLAN.md"):
            self.assertIn("📝 Spec written → 🎨 Mockup ready → ✅ Spec approved", read(rel), rel)

    def test_an_approved_mockup_is_defined_in_one_place(self):
        conventions = read("shared/conventions.md")
        for words in (
                "**What counts as an approved mockup**, for `/sam:mockup-screen` and `/sam:build`:",
                "- The spec is ✅ Spec approved, 🔨 Building or 🎉 Done, and it has a mockup: a row in the approval "
                "table of its `### Mockup` part, or a mockup from sam 0.1 (approved in 0.1 or not).",
                "If nothing took that approval back since, finish `/sam:mockup-screen` §4 item 6, without asking "
                "again or writing a row twice",
                "an approval or review from sam 0.1 doesn't count: the user looks again",
                "Parts headed \"(sam 0.1)\" aren't the `### Mockup` part",
                "goes in a new `### Mockup` part from the template",
                "- An ⏳ Open round, or a spec change the mockup doesn't have yet, takes the approval back, until the "
                "screen is 🎉 Done",
                "below its last `Mockup …` row (or below its row with the Reason `Move to sam 0.2`, if that one comes "
                "later)",
                "each spec whose screen shows or sends what changed gets such a row too, naming the endpoint",
                "- An approved mockup is \"not connected yet\" until its screen is 🎉 Done for the first time. Just "
                "before that, the spec's Change History gets the row `Mockup connected`, so that this can be told "
                "whatever the status is later. From then on the mockup is history: when the spec changes (✏️ Spec "
                "changed), `/sam:build` changes the screen like any other built one."):
            self.assertIn(words, conventions)
        for rel in (MOCKUP, BUILD):
            self.assertIn("`conventions.md` §5 says what counts", read(rel), rel)
            self.assertNotIn("\"Approved mockup\" means", read(rel), rel)
        self.assertIn("Each spec gets a Change History row with the Reason `Move to sam 0.2`.",
                      read("shared/upgrading-from-0.1.md"))

    def test_a_program_that_already_runs_is_left_alone(self):
        """The user's own app may run on the same port, with real data behind it."""
        rules = read("shared/rules.md")
        for words in (
                "- **A port that is taken.** ",
                "never stop that program, and never use it for a test, a check or a screenshot: start yours on a "
                "free port",
                "(AskUserQuestion, header `Port`): **It's closed, go on** / **Stop here**",
                "Stop only the programs you started."):
            self.assertIn(words, rules)
        skill = read(MOCKUP)
        for words in (
                "Take them from the frontend you started in Mock Mode, never from one that already runs "
                "(`rules.md` §6), and stop it afterwards.",
                "**Start** your own API on the test database, and your own frontend in its normal mode, with Mock "
                "Mode off, calling that API.",
                "if a port is taken, follow `rules.md` §6"):
            self.assertIn(words, skill)

    def test_a_module_is_approved_when_every_screen_has_an_approved_spec(self):
        for rel in ("shared/conventions.md", MOCKUP, BUILD):
            self.assertIn("every screen of the module has an approved spec", read(rel), rel)
        for rel in (MOCKUP, BUILD):
            self.assertIn("unless it is already there", read(rel), rel)

    def test_frontmatter_values_are_plain_yaml(self):
        """An unquoted value with ": " or " #" in it isn't YAML: a strict reader loses the whole block."""
        files = glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md")) + glob.glob(os.path.join(ROOT, "agents", "*.md"))
        self.assertGreaterEqual(len(files), 7)
        for path in files:
            rel = os.path.relpath(path, ROOT)
            block = re.match(r"---\n(.*?)\n---\n", read(rel), re.S).group(1)
            for line in block.splitlines():
                value = line.partition(": ")[2]
                if value.startswith('"'):
                    self.assertTrue(value.endswith('"') and value.count('"') == 2, rel + ": " + line)
                else:
                    self.assertFalse(": " in value or " #" in value or value.startswith("["), rel + ": " + line)

    def test_every_command_may_read_sams_own_files(self):
        """sam's folder is outside the project: without this line Claude Code asks before it reads sam's rules.

        Two forms of the same folder: Windows paths start with a drive letter, and elsewhere only a path with two
        slashes at its start is absolute in a permission rule.
        """
        line = "Read(${CLAUDE_PLUGIN_ROOT}/**), Read(/${CLAUDE_PLUGIN_ROOT}/**)"
        paths = glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md"))
        self.assertGreaterEqual(len(paths), 4)
        for path in paths:
            rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
            self.assertEqual(frontmatter(rel).get("allowed-tools"), line, rel)

    def test_mockup_ready_is_a_screen_status(self):
        conventions = read("shared/conventions.md")
        self.assertIn("🎨 Mockup ready", conventions)
        self.assertIn("### Mockup", conventions)

    def test_the_spec_template_has_a_mockup_part(self):
        template = read("skills/build/templates/screen.md")
        for line in ("### Mockup", "| State | Screenshots |", "| Round | Date | Feedback | Kind | Status |",
                     "| Approved by | Date |", "- Real check: ", "- Normal build: "):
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


class ReviewersTest(unittest.TestCase):
    def test_every_agent_names_all_the_files_with_secrets(self):
        """The agents don't read rules.md, so each names the files of its section 6 itself."""
        secrets = next(line for line in read("shared/rules.md").splitlines() if line.startswith("- **Secrets.**"))
        patterns = re.findall(r"`([^`]+)`", secrets.split(" Grep only")[0])
        self.assertGreaterEqual(len(patterns), 11)
        for rel in REVIEWERS + ("agents/expert.md",):
            text = read(rel)
            self.assertIn("Never open, search or print files that may hold passwords or keys: ", text, rel)
            for pattern in patterns:
                self.assertIn("`%s`" % pattern, text, rel)

    def test_mock_mode_stays_out_of_the_normal_build(self):
        skill = read(MOCKUP)
        self.assertIn("**The normal build never contains the dummy data** or Mock Mode.", skill)
        self.assertIn("**The normal build check** (after **Set it up**, and once in every run that connects a screen", skill)
        for rel in REVIEWERS:
            text = read(rel)
            self.assertIn("load only behind the development switch, in a way the normal build leaves out, "
                          "with no plain import from normal code", text, rel)
            self.assertIn("A switch read while the app runs (a query string, local storage) doesn't count", text, rel)

    def test_both_end_the_same_way(self):
        for rel in REVIEWERS:
            self.assertIn("\"N must fix, N client decisions, N could improve\"", read(rel), rel)

    def test_the_build_reviewer_runs_on_opus(self):
        meta = frontmatter("agents/build-reviewer.md")
        self.assertEqual((meta["model"], meta["effort"]), ("opus", "high"))


class MockupScreenSkillTest(unittest.TestCase):
    SKILL = MOCKUP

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

    def test_its_stops_and_its_approval_question(self):
        for rel in (MOCKUP, BUILD):
            self.assertIn("This step needs step 2 (Database) to be approved first. Run `/sam:db` to finish it.",
                          read(rel), rel)
        text = read(self.SKILL)
        for words in (
                "with one question per screen (at most 4 screens per round; more screens, more rounds), "
                "header = the screen ID",
                "Approving means the screen looks and works as you want; sam then connects it to the real API.",
                "Options: **Approve** · **Change something** · **Not yet**.",
                "Run `/sam:mockup-screen <SCREEN ID>` again when you've looked, or type what to change after it."):
            self.assertIn(words, text)

    def test_a_refused_run_writes_nothing(self):
        text = read(self.SKILL)
        stop = text.index("A run that stops here writes nothing.")
        self.assertLess(text.index("This project's pages are made on the server"), stop)
        self.assertLess(stop, text.index("Set step 3 to 🔄 Working"))

    def test_a_run_cut_off_after_approval_connects_next_time(self):
        text = read(self.SKILL)
        for words in ("with an approved mockup, not connected yet", "don't build it or ask again",
                      "For a 🎨 screen that was approved just before its run stopped, only finish item 6."):
            self.assertIn(words, text)

    def test_a_mockup_from_0_1_is_looked_at_again(self):
        self.assertIn("| 📝 Spec written, with a mockup from sam 0.1 in its Build Record | Check the spec against its "
                      "sources, as build §1 does, and run `check_links.py`. Then treat it as 🎨 Mockup ready",
                      read(self.SKILL))

    def test_a_change_takes_the_approval_back(self):
        text = read(self.SKILL)
        for words in (
                "If there is an answer that changes what the screen shows, does or sends, a typed change, an ⏳ Open "
                "round, or a spec change the mockup doesn't have yet: make it as a round, and ask again (§4).",
                "| ✅ Spec approved, with no mockup approved yet |",
                "| ✅ Spec approved or 🔨 Building, with a mockup that was approved (a row in its approval table, or a "
                "mockup from sam 0.1), not connected yet |",
                "| 🔨 Building, with no mockup that was approved |",
                "Finish any ⏳ Open round (first take the old row out of the approval table, if it is still there).",
                "Then make each answer that changes what the screen shows, does or sends, each typed change, and each "
                "spec change the mockup doesn't have yet, as a round (§4).",
                "an answer or a typed change isn't a round: put it into the spec first",
                "A round starts with a round row for each change (⏳ Open; ✅ Done when made), so that a run that "
                "stops loses none. Then set 🎨 Mockup ready, and take the screen's row out of the approval table",
                "`Mockup built | Step 3`", "`Mockup round <N>: <what changed>`",
                "`Mockup approved, with its spec, by <name> | Step 3`"):
            self.assertIn(words, text)

    def test_approved_screens_connect_when_no_question_is_left(self):
        text = read(self.SKILL)
        for words in (
                "take the approved screens first (items 3 and 6, without connecting them yet), then the changes",
                "Connect the approved ones together (§5) as soon as no question is left to ask",
                "with more than one screen, once no question is left to ask (item 2)"):
            self.assertIn(words, text)

    def test_a_changed_endpoint_brings_its_screens_in_line(self):
        text = read(self.SKILL)
        for words in ("bring the built screens that use it in line in the same run", "Set each 🎉 Done again",
                      "any brought in line because an endpoint changed",
                      "**Other finished mockups that aren't connected yet** (🎨, ✅ or 🔨)"):
            self.assertIn(words, text)

    def test_the_small_gaps_of_the_last_review(self):
        text = read(self.SKILL)
        for words in (
                "the ones whose mockup was started but not finished (📝 or ✅, with a `### Mockup` part that has no "
                "approval row)",
                "(in a run that connects both, until the login screen's real check passed)"):
            self.assertIn(words, text)
        build = read(BUILD)
        for words in ("(the Review line of its `### Mockup` part doesn't count)",
                      "(add the module's row first, if it isn't there yet)"):
            self.assertIn(words, build)
        self.assertIn("It is in the menus exactly where the screen list's Menus name it",
                      read("agents/mockup-reviewer.md"))

    def test_it_never_names_the_skill_folder_variable(self):
        """Claude Code would turn it into mockup-screen's own folder, which has no templates."""
        text = read(self.SKILL)
        self.assertNotIn("CLAUDE_SKILL_DIR", text)
        self.assertIn("`${CLAUDE_PLUGIN_ROOT}/skills/build/templates/`", text)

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


class BuildRespectsMockupsTest(unittest.TestCase):
    def test_build_skips_waiting_mockups_and_connects_approved_ones(self):
        build = read("skills/build/SKILL.md")
        for words in ("🎨 Mockup ready", "`/sam:mockup-screen` §5", "`/sam:mockup-screen <screen ID>`"):
            self.assertIn(words, build)
        self.assertNotIn("switch its data from mock to the real endpoints", build)
        for heading in ("## 1. Specs", "## 2. Approval", "## 3. Common code", "## 4. Each screen",
                        "## 5. End of the module"):
            self.assertIn(heading, build)

    def test_what_build_does_with_each_kind_of_mockup(self):
        build = read(BUILD)
        for words in (
                "| 🎨 Mockup ready with no approval row, or 📝 Spec written with a sam 0.1 mockup in its Build Record "
                "| It waits for `/sam:mockup-screen`: don't rewrite or approve its spec, and don't build it |",
                "with a `### Mockup` part that has no approval row (a mockup was started) | It waits in the same way |",
                "| 📝 Spec written, 🎨 Mockup ready, ✅ Spec approved or 🔨 Building, with an ⏳ Open round or with a "
                "spec change its mockup doesn't have yet (`conventions.md` §5) | It waits in the same way",
                "with an approved mockup, not connected yet", "don't build the screen or ask again",
                "are not part of this approval"):
            self.assertIn(words, build)

    def test_a_built_screen_never_waits_for_a_mockup(self):
        """mockup-screen sends a ✏️ screen to build: a row that sends it back would be a dead end."""
        self.assertIn("| 🎉 Done or ✏️ Spec changed | Already built: say so, and skip it.", read(MOCKUP))
        rows = [line for line in read(BUILD).splitlines() if line.startswith("   | ") and "It waits" in line]
        self.assertEqual(len(rows), 3)
        for row in rows:
            for status in ("🎉", "✏️"):
                self.assertNotIn(status, row)

    def test_a_connected_mockup_is_history_whatever_the_status(self):
        """A change to a built screen may be cut off at ✅ or 🔨, where mockups wait too. The row tells them apart."""
        mockup = read(MOCKUP)
        for words in (
                "- **Each screen named**, by its status (one whose mockup is connected counts as 🎉 Done here, whatever "
                "its status):",
                "- **No screen ID:** name the screens whose mockup isn't connected yet: the ones that wait for a look",
                "every mockup, round, approval and connection adds a `Mockup …` row to the spec's Change History",
                "add the Change History row `Mockup connected | Step 3`, then set it 🎉 Done."):
            self.assertIn(words, mockup)
        build = read(BUILD)
        for words in (
                "A screen whose mockup is connected is like any other built one, whatever its status. Screens with a "
                "mockup that isn't connected yet (`/sam:mockup-screen`;",
                "**A screen with an approved mockup, not connected yet,** isn't built again"):
            self.assertIn(words, build)

    def test_a_cut_off_change_is_finished_and_reviewed(self):
        """Found by tracing every screen state through both commands, with a cut-off after every write."""
        for rel, words in (
                (MOCKUP, "unless their spec has another change that isn't built yet: leave those ✏️."),
                (MOCKUP, "do only the endpoint's part and leave it ✏️ Spec changed, with its old spec version"),
                (MOCKUP, "If its status is ✅ or 🔨, say instead that `/sam:build <SCREEN ID>` finishes it |"),
                (MOCKUP, "(the round stays ⏳ Open until that check is done)"),
                (BUILD, "(for a mockup being connected, its real check too)"),
                (BUILD, "the screens of finished modules that aren't 🎉 Done (⏸️ Later ones don't count; each with "
                        "`/sam:build <screen ID>`)"),
                ("shared/running-again.md", "- **Before you change its code**, for any of these, set the Review in its "
                                            "Build Record back to `—`"),
                ("shared/conventions.md", "At ✅ and 🔨 only this row counts."),
                ("shared/conventions.md", "was connected before sam wrote it: add the row before you change its status."),
                ("shared/conventions.md", "its approval and its connection add a row each")):
            self.assertIn(words, read(rel), rel)

    def test_build_passes_over_waiting_modules_but_never_the_login_module(self):
        build = read(BUILD)
        for words in ("a module whose unfinished screens all wait for a mockup", "is passed over too",
                      "The first module in build order (login and roles) is never passed over",
                      "if its unfinished screens all wait, name them the same way, say why, and stop (such a run "
                      "writes nothing except typed answers)"):
            self.assertIn(words, build)

    def test_build_connects_as_mockup_screen_says(self):
        build = read(BUILD)
        for words in ("Check its \"When it can connect\", and follow its items 1–6 and 8 in place of items 1, 2 and 4 "
                      "here", "and the normal build check in its §1", "Skip the showcase screenshots (item 5 here)",
                      "Record it once, as item 6 here says. Only when its real check passed too, add the row "
                      "`Mockup connected` (that file's item 8), and set 🎉 Done."):
            self.assertIn(words, build)
        self.assertIn("**When it can connect.**", read(MOCKUP))

    def test_the_build_reviewer_gets_only_built_screens(self):
        """Otherwise it reports the missing endpoints of a waiting screen, and build would build them."""
        self.assertIn("the spec files of its screens that are 🔨 Building or 🎉 Done (never one that waits for a "
                      "mockup or can't connect yet", read(BUILD))

    def test_the_build_reviewer_gets_the_specs_of_emails_and_jobs(self):
        self.assertIn("of its things that aren't screens (`docs/screens/not-screens/`), and of other modules' screens",
                      read(BUILD))
        self.assertIn("`docs/screens/not-screens/<MODULE>-<name>.md` for things that aren't screens",
                      read("agents/build-reviewer.md"))

    def test_build_reviewer_checks_the_dummy_data(self):
        reviewer = read("agents/build-reviewer.md")
        self.assertIn("Mock Mode", reviewer)
        self.assertIn("normal build", reviewer)


class DefaultsTest(unittest.TestCase):
    def test_code_rules_have_a_sample_data_row(self):
        """The default text is a mark: init writes it, and mockup-screen reads it."""
        default = "(only for `/sam:mockup-screen`: decided on the first mockup)"
        self.assertRegex(read("skills/init/defaults/code-rules.md"),
                         r"(?m)^\| Sample data \|.*\| " + re.escape(default) + r" \|$")
        self.assertIn(default, read(MOCKUP))

    def test_design_levels_mention_mockups(self):
        self.assertIn("`/sam:mockup-screen`", read("skills/init/defaults/design-system.md"))

    def test_old_mockups_are_approved_by_looking(self):
        text = read("shared/upgrading-from-0.1.md")
        for words in (
                "A screen with a sam 0.1 mockup in its Build Record is the exception: it waits for `/sam:mockup-screen`",
                "A mockup whose spec isn't approved is treated as 🎨 Mockup ready",
                "headed `### Mockup (sam 0.1)`, and stay there as history"):
            self.assertIn(words, text)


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
        for words in ("mockup-screen/", "mockup-reviewer.md", "🎨 Mockup ready", "#### Mockups first",
                      "    mockup-screen/SKILL.md ", "    mockup-reviewer.md "):
            self.assertIn(words, plan)
        for words in ("mockups in Mock Mode and screen review rounds", "mockups, for clients who must see screens"):
            self.assertNotIn(words, plan)


class VersionTest(unittest.TestCase):
    def test_the_version_agrees_everywhere(self):
        version = json.loads(read(".claude-plugin/plugin.json"))["version"]
        self.assertIn("Version %s:" % version, read("PLAN.md")[:600])
        readme = read("README.md")
        for words in ("**Status: %s," % version, "(now %s)" % version, "`v%s`" % version):
            self.assertIn(words, readme)
        self.assertRegex(read("CHANGELOG.md"), r"\n## \[%s\] — \d{4}-\d{2}-\d{2}\n" % re.escape(version))


class LicenseTest(unittest.TestCase):
    def test_sam_has_the_mit_license(self):
        self.assertTrue(read("LICENSE").startswith("MIT License\n"))
        self.assertIn('"license": "MIT"', read(".claude-plugin/plugin.json"))


if __name__ == "__main__":
    unittest.main()
