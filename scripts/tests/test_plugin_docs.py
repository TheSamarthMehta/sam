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


class DefaultsTest(unittest.TestCase):
    def test_code_rules_have_a_sample_data_row(self):
        self.assertIn("| Sample data |", read("skills/init/defaults/code-rules.md"))

    def test_design_levels_mention_mockups(self):
        self.assertIn("`/sam:mockup-screen`", read("skills/init/defaults/design-system.md"))

    def test_old_mockups_are_approved_by_looking(self):
        text = read("shared/upgrading-from-0.1.md")
        self.assertIn("🎨 Mockup ready", text)
        self.assertIn("`/sam:mockup-screen`", text)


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


class LicenseTest(unittest.TestCase):
    def test_sam_has_the_mit_license(self):
        self.assertTrue(read("LICENSE").startswith("MIT License\n"))
        self.assertIn('"license": "MIT"', read(".claude-plugin/plugin.json"))


if __name__ == "__main__":
    unittest.main()
