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


if __name__ == "__main__":
    unittest.main()
