"""Tests for check_links.py. Run from the sam folder:

    python -m unittest discover -s scripts/tests -v
"""

import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import check_links  # noqa: E402

RULES_HEAD = (
    "# Business Rules\n\n> Step 1 · Last updated: 11-Dec-2026\n\n"
    "| ID | Rule | Why | Type | Applies to | Source |\n"
    "|----|------|-----|------|------------|--------|\n"
)
LEGAL_HEAD = (
    "# Legal Rules\n\n> Step 1 · Last updated: 11-Dec-2026\n\n"
    "| ID | Law or rule | What it requires (simple words) | What it means for this system "
    "| Applies to | Source | Status |\n"
    "|----|----|----|----|----|----|----|\n"
)
FEATURES_HEAD = (
    "# Modules and Features\n\n> Step 2 · Last updated: 11-Dec-2026\n\n"
    "## Modules\n| Code | Module | What it covers | Main users | Features |\n"
    "|------|--------|----------------|------------|----------|\n"
    "| FEE | Fees | Fees and receipts | Accountant | 1 |\n\n"
    "## FEE — Fees\n"
    "| ID | Feature | Description | Used by | Priority | Links | Source |\n"
    "|----|---------|-------------|---------|----------|-------|--------|\n"
)
QUESTIONS_HEAD = (
    "# Open Questions\n\n> Steps 1–9 · Last updated: 11-Dec-2026\n"
    "> To answer, paste them, for example `Q-03: (b)`.\n\n## General\n"
    "| ID | Question | Why it matters | Related | Ask to | Priority | Status | Answer | Raised in |\n"
    "|----|----------|----------------|---------|--------|----------|--------|--------|-----------|\n"
)
HISTORY = ("\n## Change History\n| Date | Change | Reason |\n|------|--------|--------|\n"
           "| 11-Dec-2026 | Created BR-99 | Step 1 |\n")
ROLES_TABLE = (
    "# Roles and Permissions\n\n> Step 3 · Last updated: 11-Dec-2026\n> Review: ⏳ Not yet\n\n"
    "## Roles\n"
    "| Role | Who they are | Main work | Device | Users now | In 3 years | Online at once "
    "| Source |\n|----|----|----|----|----|----|----|----|\n"
    "| Accountant | Office accounts staff | Fees and receipts | Desktop | 1 | 2 | 1 | User |\n"
    "| Director | The owner | Approvals | Both | 1 | 1 | 1 | User |\n\n"
    "**Totals:** 2 users now; at most 2 online at the same time.\n\n"
    "## Who sees what\n| Record | Accountant | Director | Source |\n|----|----|----|----|\n"
    "| FeePayment | All | All | User |\n\n"
    "## Permissions\n\n### FEE — Fees\n"
)
PERMISSIONS_HEAD = ("| Feature | Accountant | Director | Scope | Source |\n"
                    "|---------|------------|----------|-------|--------|\n")
WORKFLOW_HEAD = (
    "# Workflow: FeePayment\n\n> Step 3 · Last updated: 11-Dec-2026\n\n## Moves\n"
    "| From | To | What happens | Who | Feature | Rules | Happens by itself | Source |\n"
    "|------|----|--------------|-----|---------|-------|-------------------|--------|\n"
)

# ---- a small project after step 4: 4 features, 2 screens, 1 thing that isn't a screen ----
MODULES_4 = (
    "# Modules and Features\n\n> Step 2 · Last updated: 11-Dec-2026\n\n"
    "## Modules\n| Code | Module | What it covers | Main users | Features |\n"
    "|------|--------|----------------|------------|----------|\n"
    "| FEE | Fees | Fees and receipts | Accountant | 4 |\n\n"
    "## FEE — Fees\n"
    "| ID | Feature | Description | Used by | Priority | Links | Source |\n"
    "|----|---------|-------------|---------|----------|-------|--------|\n"
    "| F-FEE-01 | Take payment | Records a fee payment | Accountant | Must | — | SRS §3.1 |\n"
    "| F-FEE-02 | Waive late fee | Waives a late fee | %s | Must | — | SRS §3.2 |\n"
    "| F-FEE-03 | Fee rules | Shows the fee rules | Accountant, Director | Should | — | SRS §3.3 |\n"
    "| F-FEE-04 | Reminder SMS | Sends a reminder | System | Should | — | SRS §3.4 |\n"
)
PERMISSION_ROWS = (
    "| F-FEE-01 Take payment | ✅ | — | | SRS §3.1 |\n"
    "| F-FEE-02 Waive late fee | — | %s | | SRS §3.2 |\n"
    "| F-FEE-03 Fee rules | ✅ | ✅ | | SRS §3.3 |\n"
    "| F-FEE-04 Reminder SMS | — | — | System | SRS §3.4 |\n"
)
INDEX_HEAD = (
    "# Screens\n\n> Steps 4–8 · Last updated: 12-Dec-2026\n> Review: ⏳ Not yet\n\n"
    "## Screens\n\n### FEE — Fees\n"
    "| Screen | Name | Kind | Who can open | Features | Status |\n"
    "|--------|------|------|--------------|----------|--------|\n"
)
LIST_ROW = ("| SCR-FEE-01 | [Fee Payment List](SCR-FEE-01-fee-payment-list.md) | List "
            "| Accountant, Director | F-FEE-01, F-FEE-02 | 📝 Draft |\n")
RULES_ROW = "| SCR-FEE-02 | [Fee Rules](SCR-FEE-02-fee-rules.md) | Details | Every role | F-FEE-03 | 📝 Draft |\n"
NOT_SCREENS = (
    "\n## Not screens\n| What | Kind | Features | How it is handled | Source |\n"
    "|------|------|----------|-------------------|--------|\n"
    "| Reminder SMS | Message | F-FEE-04 | Sent on the 5th | SRS §3.4 |\n"
)
MENUS = (
    "\n## Menus\n\n### Accountant\n- Home: Fee Payment List (SCR-FEE-01)\n\n"
    "### Director\n- Home: Fee Payment List (SCR-FEE-01)\n- Fees: Fee Rules (SCR-FEE-02)\n"
)
LIST_BUTTONS = ("| Take payment | Accountant | Due → Paid | F-FEE-01 | — |\n"
                "| Waive | Director | The late fee becomes 0 | F-FEE-02 | — |\n")


def screen_file(item, name, features, records, who, buttons="", status="📝 Draft",
                source="SRS §3.1", more=""):
    return ("# %s: %s\n\n> Steps 4–8 · Last updated: 12-Dec-2026\n\n## 1. Basic Info\n"
            "| Item | Value |\n|------|-------|\n| Module | FEE (Fees) |\n| Kind | List |\n"
            "| Features | %s |\n| Records | %s |\n| Who can open | %s |\n| Device | Desktop |\n"
            "| Status | %s |\n| Source | %s |\n\n## 4. Buttons\n"
            "| Button | Who sees it | What happens | Feature | Rules |\n"
            "|--------|-------------|--------------|---------|-------|\n%s\n%s"
            % (item, name, features, records, who, status, source, buttons, more) + HISTORY)


class CheckLinksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.docs = os.path.join(self.tmp, "docs")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, rel, text):
        path = os.path.join(self.docs, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)

    def run_main(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            code = check_links.main(["check_links.py"] + list(args))
        return code, printed.getvalue()

    def problems(self):
        _, found = check_links.check(self.docs)
        return sorted((label, message) for _, _, label, message in found)

    def base(self, rule_applies="Fee payment; F-FEE-01", feature_links="BR-01, Q-01",
             q_related="F-FEE-01", used_by="System"):
        self.write("domain/business-rules.md", RULES_HEAD
                   + "| BR-01 | Late fee is ₹100 a week. | On time | Calculation | %s | User |\n"
                   % rule_applies + HISTORY)
        self.write("requirements/modules.md", FEATURES_HEAD
                   + "| F-FEE-01 | Late fee | Adds the late fee | %s | Must | %s | SRS §3.4 |\n"
                   % (used_by, feature_links))
        self.write("requirements/open-questions.md", QUESTIONS_HEAD
                   + "| Q-01 | Part weeks? | Money | %s | Director | 🟡 Medium | ⏳ Pending | — "
                     "| Step 2 |\n" % q_related)

    def test_clean_docs_pass(self):
        self.base()
        code, printed = self.run_main(self.docs)
        self.assertEqual(code, 0, printed)
        self.assertIn("OK:", printed)

    def test_one_way_link_is_reported(self):
        self.base(q_related="SRS §3.4")
        self.assertEqual(self.problems(), [("ONE-WAY", "F-FEE-01 names Q-01, but Q-01 "
                                            "(requirements/open-questions.md:9) doesn't name F-FEE-01")])

    def test_an_item_naming_a_question_needs_the_question_to_name_it(self):
        self.base()
        self.write("domain/legal-rules.md", LEGAL_HEAD
                   + "| LR-01 | DPDP | Consent | Consent step (Q-01) | F-FEE-01 | Web | ⏳ To check |\n")
        self.write("requirements/modules.md", FEATURES_HEAD
                   + "| F-FEE-01 | Late fee | Adds the late fee | System | Must | BR-01, LR-01, Q-01 "
                     "| SRS §3.4 |\n")
        self.assertEqual(self.problems(), [("ONE-WAY", "LR-01 names Q-01, but Q-01 "
                                            "(requirements/open-questions.md:9) doesn't name LR-01")])

    def test_a_question_may_name_a_rule_without_a_link_back(self):
        self.base(q_related="F-FEE-01, BR-01")
        self.assertEqual(self.problems(), [])

    def test_feature_and_legal_rule_link_both_ways(self):
        self.base(feature_links="BR-01, Q-01, LR-01")
        self.write("domain/legal-rules.md", LEGAL_HEAD
                   + "| LR-01 | DPDP | Consent | A consent step | Student | Web | ⏳ To check |\n")
        self.assertEqual(self.problems(), [("ONE-WAY", "F-FEE-01 names LR-01, but LR-01 "
                                            "(domain/legal-rules.md:7) doesn't name F-FEE-01")])

    def test_business_and_legal_rules_may_name_each_other(self):
        self.base()
        self.write("domain/legal-rules.md", LEGAL_HEAD
                   + "| LR-01 | GST | Tax invoice | Receipt numbers per year (BR-01) | Receipt | Web "
                     "| ⏳ To check |\n")
        self.assertEqual(self.problems(), [])

    def test_unknown_id_is_reported(self):
        self.base(feature_links="BR-01, Q-01, LR-07")
        self.assertIn(("UNKNOWN", "LR-07 is named here but defined nowhere"), self.problems())

    def test_duplicate_definition_is_reported(self):
        self.base()
        self.write("requirements/non-functional.md",
                   "# NFR\n\n> Step 2 · Last updated: 11-Dec-2026\n\n| ID | Requirement |\n"
                   "|----|----|\n| Q-01 | Oops |\n")
        self.assertIn("DUPLICATE", [label for label, _ in self.problems()])

    def test_same_kind_see_also_is_not_required_both_ways(self):
        self.base()
        self.write("domain/business-rules.md", RULES_HEAD
                   + "| BR-01 | Late fee is ₹100 a week. | On time | Calculation | F-FEE-01 | User |\n"
                   + "| BR-02 | No late fee in holidays (see BR-01). | Fair | Other | — | User |\n")
        self.assertEqual(self.problems(), [])

    def test_removed_items_are_skipped(self):
        self.base()
        self.write("requirements/modules.md", FEATURES_HEAD
                   + "| F-FEE-01 | Late fee | Adds the late fee | System | Must | BR-01, Q-01 | SRS §3.4 |\n"
                   + "| ~~F-FEE-02~~ | ~~Old~~ | ~~x~~ | ~~System~~ | ~~Could~~ | ~~BR-01~~ "
                     "| ❌ Removed: merged into F-FEE-01 |\n")
        self.assertEqual(self.problems(), [])

    def test_module_feature_count_must_match(self):
        self.base()
        self.write("requirements/modules.md", FEATURES_HEAD
                   + "| F-FEE-01 | Late fee | Adds the late fee | System | Must | BR-01, Q-01 | SRS §3.4 |\n"
                   + "| F-FEE-02 | Receipt | Prints a receipt | Accountant | Must | — | SRS §3.5 |\n")
        self.assertEqual(self.problems(), [("COUNT", "module FEE says 1 features, but 2 are listed "
                                            "(not counting removed ones)")])

    def test_srs_numbers_are_not_sam_ids(self):
        self.base()
        self.write("requirements/srs-coverage.md",
                   "# SRS Coverage\n\n> Step 2 · Last updated: 11-Dec-2026\n\n"
                   "| SRS ref | Page | Requirement (first words) | Went to | Notes |\n"
                   "|---------|------|---------------------------|---------|-------|\n"
                   "| NFR-09 | 12 | The BR-77 rule says | F-FEE-01 | SRS NFR-09 is also Q-01 |\n")
        self.assertEqual(self.problems(), [])

    def test_change_history_and_quoted_notes_are_ignored(self):
        self.base()
        found = " ".join(message for _, message in self.problems())
        self.assertNotIn("BR-99", found)
        self.assertNotIn("Q-03", found)

    def test_sam_copies_and_standards_are_skipped(self):
        self.base()
        self.write("requirements/srs/SRS.pdf.extracted.md", "> Text extracted\n\nBR-55 and Q-77\n")
        self.write("requirements/srs/samples/notes.md", "Q-88\n")
        self.write("domain/other.extracted.md", "Q-66\n")
        self.write("standards/naming-rules.md", "| Thing | Example |\n|---|---|\n| Feature | F-APT-01 |\n")
        self.assertEqual(self.problems(), [])

    def test_entity_rules_line_needs_the_rule_to_name_it(self):
        self.base(rule_applies="Fee accounts; F-FEE-01")
        self.write("domain/entities.md",
                   "# Main Things\n\n> Step 1 · Last updated: 11-Dec-2026\n\n"
                   "## FeeAccount\n- **What it is:** a student's fee account\n- **Rules:** BR-01\n\n"
                   "## Batch\n- **Rules:** BR-01\n")
        self.assertEqual(self.problems(), [("ENTITY", "Batch lists BR-01, but BR-01's Applies to "
                                            "(domain/business-rules.md:7) doesn't name Batch")])

    def test_rule_applying_to_an_entity_needs_its_rules_line(self):
        self.base(rule_applies="Test result; F-FEE-01")
        self.write("domain/entities.md",
                   "# Main Things\n\n> Step 1 · Last updated: 11-Dec-2026\n\n"
                   "## Test\n- **Rules:** —\n\n## TestResult\n- **Rules:** —\n")
        self.assertEqual(self.problems(), [("ENTITY", "BR-01 applies to TestResult, but TestResult's "
                                            "Rules line (domain/entities.md:8) doesn't list BR-01")])

    def test_entity_heading_with_a_short_form(self):
        self.base(rule_applies="Goods receipt notes; F-FEE-01")
        self.write("domain/entities.md",
                   "# Main Things\n\n> Step 1 · Last updated: 11-Dec-2026\n\n"
                   "## GoodsReceiptNote (GRN)\n- **Rules:** BR-01\n")
        self.assertEqual(self.problems(), [])

    def test_escaped_pipes_stay_in_their_cell(self):
        self.base(feature_links="BR-01 \\| Q-01")
        self.assertEqual(self.problems(), [])

    def test_missing_folder(self):
        code, printed = self.run_main(os.path.join(self.tmp, "nope"))
        self.assertEqual(code, 2)
        self.assertIn("folder not found", printed)

    def test_problem_exit_code_and_listing(self):
        self.base(q_related="—")
        code, printed = self.run_main(self.docs)
        self.assertEqual(code, 1)
        self.assertIn("ONE-WAY", printed)
        self.assertIn("requirements/modules.md:", printed)

    # ---- roles and workflows (step 3) ----

    def roles(self, rows="| F-FEE-01 Late fee | ✅ | — | | SRS §3.4 |\n", head=PERMISSIONS_HEAD):
        self.write("roles.md", ROLES_TABLE + head + rows + HISTORY)

    def labels(self):
        return [label for label, _ in self.problems()]

    def test_roles_are_checked_only_once_step_3_has_run(self):
        self.base(used_by="Clerk")
        self.assertEqual(self.problems(), [])

    def test_clean_roles_pass(self):
        self.base(used_by="Accountant")
        self.roles()
        self.write("workflows/fee-payment.md",
                   WORKFLOW_HEAD + "| Due | Paid | Fee taken | Accountant | F-FEE-01 | BR-01 | Receipt "
                                   "| SRS §3.4 |\n")
        code, printed = self.run_main(self.docs)
        self.assertEqual(code, 0, printed)

    def test_assumed_system_and_undecided_cells(self):
        self.base(used_by="Accountant (assumed), System")
        self.roles("| F-FEE-01 Late fee | ✅ | ? | | (not decided: Q-01) |\n")
        self.assertEqual(self.problems(), [])

    def test_unknown_role_in_used_by(self):
        self.base(used_by="Accountant, Clerk")
        self.roles()
        self.assertIn(("ROLE", "F-FEE-01's Used by names Clerk, but roles.md doesn't define it"),
                      self.problems())

    def test_feature_needs_a_permissions_row(self):
        self.base(used_by="Accountant")
        self.roles(rows="")
        self.assertEqual(self.problems(), [
            ("MATRIX", "F-FEE-01 has no row in the permissions tables of roles.md")])

    def test_used_by_must_match_the_permissions_row(self):
        self.base(used_by="Accountant")
        self.roles("| F-FEE-01 Late fee | ✅ | ✅ | | SRS §3.4 |\n")
        self.assertEqual(self.problems(), [
            ("MATRIX", "F-FEE-01: the permissions table allows Accountant, Director, but its Used by "
                       "(requirements/modules.md:13) says Accountant")])

    def test_permissions_column_must_be_a_role(self):
        self.base(used_by="Accountant")
        self.roles(head="| Feature | Accountant | Cashier | Scope | Source |\n|---|---|---|---|---|\n")
        self.assertEqual(self.labels(), ["ROLE"])

    def test_a_second_permissions_row_is_reported(self):
        self.base(used_by="Accountant")
        self.roles("| F-FEE-01 Late fee | ✅ | — | | SRS §3.4 |\n| F-FEE-01 Again | ✅ | — | | User |\n")
        self.assertEqual(self.labels(), ["MATRIX"])

    def test_role_defined_twice(self):
        self.base(used_by="Accountant")
        self.write("roles.md", ROLES_TABLE.replace(
            "| Director | The owner", "| Accountant | Again | x | x | 1 | 1 | 1 | User |\n"
                                     "| Director | The owner") + PERMISSIONS_HEAD
                   + "| F-FEE-01 Late fee | ✅ | — | | SRS §3.4 |\n")
        self.assertEqual(self.labels(), ["DUPLICATE"])

    def test_move_needs_the_permission(self):
        self.base(used_by="Accountant")
        self.roles()
        self.write("workflows/fee-payment.md",
                   WORKFLOW_HEAD + "| Due | Waived | Waive the fee | Director | F-FEE-01 | BR-01 | — "
                                   "| User |\n| Due | Late | The 10th passes | System | F-FEE-01 | BR-01 "
                                   "| Late fee added | SRS §3.4 |\n")
        self.assertEqual(self.problems(), [
            ("MOVE", "Director makes this move with F-FEE-01, but the permissions table doesn't let "
                     "Director use it")])

    def test_unknown_role_in_a_move(self):
        self.base(used_by="Accountant")
        self.roles()
        self.write("workflows/fee-payment.md",
                   WORKFLOW_HEAD + "| Due | Paid | Fee taken | Clerk | F-FEE-01 | BR-01 | — | User |\n")
        self.assertEqual(self.problems(), [
            ("ROLE", "Who names Clerk, but roles.md doesn't define it (notes go in brackets)")])

    def test_who_sees_what_needs_roles_and_entities(self):
        self.base(used_by="Accountant")
        self.write("domain/entities.md", "# Entities\n\n## FeePayment\n- **What it is:** A fee paid.\n"
                                         "- **Rules:** BR-01\n")
        self.roles()
        self.assertEqual(self.problems(), [])
        self.write("roles.md", ROLES_TABLE.replace("| Record | Accountant | Director |",
                                                   "| Record | Accountant | Cashier |")
                   .replace("| FeePayment | All", "| Fee book | All") + PERMISSIONS_HEAD
                   + "| F-FEE-01 Late fee | ✅ | — | | SRS §3.4 |\n")
        self.assertEqual(self.problems(), [
            ("ROLE", "the Who sees what table has a column Cashier, but the Roles table doesn't define it"),
            ("SEES", "the Who sees what table has a row Fee book, but entities.md doesn't define it")])

    # ---- dropped questions ----

    def questions(self, rows):
        self.write("requirements/open-questions.md", QUESTIONS_HEAD + rows)

    def test_a_dropped_question_named_elsewhere_is_reported(self):
        self.base(feature_links="BR-01, Q-01, Q-02")
        self.questions("| Q-01 | Part weeks? | Money | — | Director | 🟡 Medium | ❌ Dropped "
                       "| Merged into Q-02, item 1 | Step 2 |\n"
                       "| Q-02 | 1) Part weeks? (was Q-01) | Money | F-FEE-01 | Director | 🟡 Medium "
                       "| ⏳ Pending | — | Step 2 |\n")
        self.assertEqual(self.problems(), [
            ("DROPPED", "Q-01 was dropped (requirements/open-questions.md:9), but it is still named here: "
                        "name the question it went to")])

    def test_a_dropped_question_needs_no_link_back(self):
        self.base(feature_links="BR-01, Q-02")
        self.questions("| Q-01 | Part weeks? | Money | F-FEE-01 | Director | 🟡 Medium | ❌ Dropped "
                       "| Merged into Q-02 | Step 2 |\n"
                       "| Q-02 | Part weeks? | Money | F-FEE-01 | Director | 🟡 Medium | ⏳ Pending | — "
                       "| Step 2 |\n")
        self.assertEqual(self.problems(), [])

    # ---- screens (step 4) ----

    LIST = "SCR-FEE-01-fee-payment-list.md"
    RULES = "SCR-FEE-02-fee-rules.md"

    def project(self, waive="✅", waive_used_by="Director", sees="| FeePayment | All | All | User |\n"):
        """Steps 1-3 of the small project: an entity, 4 features, 2 roles and their permissions."""
        self.write("domain/entities.md", "# Entities\n\n## FeePayment\n- **What it is:** A fee paid.\n")
        self.write("requirements/modules.md", MODULES_4 % waive_used_by)
        self.write("roles.md", ROLES_TABLE.replace("| FeePayment | All | All | User |\n", sees)
                   + PERMISSIONS_HEAD + PERMISSION_ROWS % waive + HISTORY)

    def screens(self, rows=LIST_ROW + RULES_ROW, not_screens=NOT_SCREENS, menus=MENUS, files=None):
        """Step 4: the screens index and the screen files (by default, a clean pair)."""
        self.write("screens/_index.md", INDEX_HEAD + rows + not_screens + menus + HISTORY)
        if files is None:
            files = {self.LIST: self.list_screen(), self.RULES: self.rules_screen()}
        for name, text in files.items():
            self.write("screens/" + name, text)

    def list_screen(self, who="Accountant, Director", buttons=LIST_BUTTONS, **more):
        return screen_file("SCR-FEE-01", "Fee Payment List", "F-FEE-01, F-FEE-02", "FeePayment", who,
                           buttons, **more)

    def rules_screen(self, features="F-FEE-03", records="—", **more):
        return screen_file("SCR-FEE-02", "Fee Rules", features, records, "Every role", **more)

    def test_clean_screens_pass(self):
        self.project()
        self.screens()
        code, printed = self.run_main(self.docs)
        self.assertEqual(code, 0, printed)

    def test_screens_are_checked_only_once_step_4_has_run(self):
        self.project()
        self.assertEqual(self.problems(), [])

    def test_screen_files_need_an_id_title_a_matching_name_and_a_module(self):
        self.project()
        self.screens(files={self.LIST: self.list_screen(), "SCR-FEE-09-fee-rules.md": self.rules_screen(),
                            "notes.md": "# Notes\n\nSome notes.\n",
                            "SCR-USR-01-login.md": screen_file("SCR-USR-01", "Login", "—", "—", "Anyone")})
        self.assertEqual(self.problems(), [
            ("SCREEN", "SCR-USR-01 has no row in screens/_index.md"),
            ("SCREEN", "SCR-USR-01: modules.md has no module USR"),
            ("SCREEN", "the file name should start with the screen's ID, SCR-FEE-02"),
            ("SCREEN", "the title doesn't start with a screen ID: # SCR-<MODULE>-<NN>: <name>")])

    def test_a_spec_in_the_screens_own_folder_is_its_file(self):
        """sam 0.2: docs/screens/SCR-FEE-01-fee-payment-list/spec.md, next to its screenshots."""
        self.project()
        self.screens(files={"SCR-FEE-01-fee-payment-list/spec.md": self.list_screen(),
                            "SCR-FEE-02-fee-rules/spec.md": self.rules_screen()})
        self.assertEqual(self.problems(), [])

    def test_a_screen_folder_needs_a_matching_name(self):
        self.project()
        self.screens(files={"SCR-FEE-01-fee-payment-list/spec.md": self.list_screen(),
                            "SCR-FEE-09-fee-rules/spec.md": self.rules_screen()})
        self.assertEqual(self.problems(), [
            ("SCREEN", "the folder name should start with the screen's ID, SCR-FEE-02")])

    def test_an_index_row_needs_a_screen_file(self):
        self.project()
        self.screens(rows=LIST_ROW + RULES_ROW + RULES_ROW.replace("SCR-FEE-02", "SCR-FEE-03"))
        self.assertEqual(self.problems(), [
            ("UNKNOWN", "SCR-FEE-03 is named here, but the screens folder has no file for it")])

    def test_the_index_row_must_match_the_file(self):
        self.project()
        self.screens(rows=LIST_ROW.replace("| Accountant, Director |", "| Accountant |")
                     .replace("📝 Draft", "🗄️ DB Mapped") + RULES_ROW)
        self.assertEqual(self.problems(), [
            ("SCREEN", "SCR-FEE-01: this row and its file (screens/%s:1) differ in Who can open, Status"
             % self.LIST)])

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

    def test_basic_info_rows_and_records(self):
        self.project()
        self.screens(files={self.LIST: self.list_screen().replace("| Records | FeePayment |\n", ""),
                            self.RULES: self.rules_screen(records="Fee book")})
        self.assertEqual(self.problems(), [
            ("SCREEN", "SCR-FEE-01's Basic Info has no row for Records"),
            ("SCREEN", "SCR-FEE-02 shows Fee book, but entities.md doesn't define it")])

    def test_each_role_must_reach_the_features_it_may_use(self):
        self.project()
        rows = LIST_ROW.replace("| Accountant, Director | F-FEE-01, F-FEE-02 |", "| Accountant | F-FEE-01 |")
        menus = MENUS.replace("- Home: Fee Payment List (SCR-FEE-01)\n- Fees", "- Fees")
        files = {self.LIST: screen_file("SCR-FEE-01", "Fee Payment List", "F-FEE-01", "FeePayment",
                                        "Accountant", LIST_BUTTONS.split("\n")[0] + "\n"),
                 self.RULES: self.rules_screen()}
        self.screens(rows=rows + RULES_ROW, menus=menus, files=files)
        self.assertEqual(self.problems(), [
            ("REACH", "F-FEE-02: Director may use it, but no screen they can open has it, "
                      "and it isn't under Not screens")])
        self.screens(rows=rows + RULES_ROW, menus=menus, files=files,
                     not_screens=NOT_SCREENS + "| Waiver by email | Other | F-FEE-02 | Approved by email "
                                               "| SRS §3.2 |\n")
        self.assertEqual(self.problems(), [])

    def test_undecided_and_system_features(self):
        self.project(waive="?", waive_used_by="—")
        rows = LIST_ROW.replace(" F-FEE-01, F-FEE-02 |", " F-FEE-01 |")
        files = {self.LIST: screen_file("SCR-FEE-01", "Fee Payment List", "F-FEE-01", "FeePayment",
                                        "Accountant, Director", LIST_BUTTONS.split("\n")[0] + "\n"),
                 self.RULES: self.rules_screen()}
        self.screens(rows=rows + RULES_ROW, not_screens="", files=files)
        self.assertEqual(self.problems(), [
            ("REACH", "F-FEE-02 is on no screen and isn't under Not screens (who may use it isn't decided yet)"),
            ("REACH", "F-FEE-04 is done by the system, but no screen and no row of Not screens names it")])
        files[self.LIST] = self.list_screen(
            buttons="| Take payment | Accountant | Due → Paid; an SMS goes out (F-FEE-04) | F-FEE-01 | — |\n"
                    "| Waive | Director (not decided: Q-01) | The late fee becomes 0 | F-FEE-02 | — |\n")
        self.screens(rows=LIST_ROW + RULES_ROW, not_screens="", files=files)
        self.assertEqual([label for label, _ in self.problems()], ["UNKNOWN"])  # Q-01 isn't in this project

    def test_buttons_follow_the_permissions(self):
        self.project()
        buttons = LIST_BUTTONS.replace("| Waive | Director |", "| Waive | Accountant, Director |") \
            + "| Rules | Clerk | Opens the rules | F-FEE-03 | — |\n"
        self.screens(files={self.LIST: self.list_screen(buttons=buttons), self.RULES: self.rules_screen()})
        self.assertEqual(self.problems(), [
            ("OPEN", "Accountant sees the Waive button (F-FEE-02), but the permissions table doesn't let "
                     "Accountant use it"),
            ("ROLE", "the Rules button's Who sees it names Clerk, but roles.md doesn't define it"),
            ("SCREEN", "the Rules button uses F-FEE-03, which isn't in SCR-FEE-01's Features")])

    def test_a_button_for_a_role_that_cant_open_the_screen(self):
        self.project()
        self.screens(rows=LIST_ROW.replace("| Accountant, Director |", "| Accountant, Director, Clerk |")
                     + RULES_ROW,
                     files={self.LIST: self.list_screen(who="Accountant, Director, Clerk"),
                            self.RULES: self.rules_screen(buttons="| Take payment | Accountant | Opens "
                                                                  "SCR-FEE-01 | — | — |\n")})
        self.assertEqual(self.problems(), [
            ("ROLE", "SCR-FEE-01's Who can open names Clerk, but roles.md doesn't define it")])
        self.screens(files={self.LIST: self.list_screen(who="Accountant"), self.RULES: self.rules_screen()},
                     rows=LIST_ROW.replace("| Accountant, Director |", "| Accountant |") + RULES_ROW,
                     menus=MENUS.replace("- Home: Fee Payment List (SCR-FEE-01)\n- Fees", "- Fees"))
        self.assertIn(("OPEN", "Director sees the Waive button, but can't open SCR-FEE-01"), self.problems())

    def test_whoever_opens_a_screen_must_see_its_records(self):
        self.project(sees="| FeePayment | All | — | User |\n")
        self.screens()
        self.assertEqual(self.problems(), [
            ("OPEN", "Director can open SCR-FEE-01, which shows FeePayment, but Who sees what gives "
                     "Director — for it")])

    def test_a_feature_on_a_screen_needs_a_role_there_that_may_use_it(self):
        self.project()
        self.screens(rows=LIST_ROW + RULES_ROW.replace("| F-FEE-03 |", "| F-FEE-03, F-FEE-04 |"),
                     files={self.LIST: self.list_screen(),
                            self.RULES: self.rules_screen(features="F-FEE-03, F-FEE-04")})
        self.assertEqual(self.problems(), [
            ("OPEN", "F-FEE-04 is on SCR-FEE-02, but none of the roles that can open it may use it")])

    def test_a_role_with_nothing_to_do_on_a_screen(self):
        self.project()
        waivers = screen_file("SCR-FEE-03", "Waivers", "F-FEE-02", "—", "Accountant, Director")
        self.screens(rows=LIST_ROW + RULES_ROW + "| SCR-FEE-03 | Waivers | List | Accountant, Director "
                                                 "| F-FEE-02 | 📝 Draft |\n",
                     files={self.LIST: self.list_screen(), self.RULES: self.rules_screen(),
                            "SCR-FEE-03-waivers.md": waivers})
        self.assertEqual(self.problems(), [
            ("OPEN", "Accountant can open SCR-FEE-03, but may use none of its features and see none of "
                     "its records")])

    def test_menus_follow_the_roles(self):
        self.project()
        self.screens(menus="\n## Menus\n\n### Accountant\n- Home: Fee Payment List (SCR-FEE-01)\n"
                           "- Fees: Fee Rules (SCR-FEE-02)\n\n### Cashier\n- Home: Fee Rules (SCR-FEE-02)\n")
        self.assertEqual(self.problems(), [
            ("ROLE", "the menu Cashier is for a role that roles.md doesn't define"),
            ("SCREEN", "Director has no menu: add a \"### Director\" section under Menus")])
        only_director = screen_file("SCR-FEE-01", "Fee Payment List", "F-FEE-02", "FeePayment", "Director",
                                    LIST_BUTTONS.split("\n")[1] + "\n")
        self.screens(rows=LIST_ROW.replace("| Accountant, Director | F-FEE-01, F-FEE-02 |",
                                           "| Director | F-FEE-02 |") + RULES_ROW,
                     files={self.LIST: only_director, self.RULES: self.rules_screen()},
                     not_screens=NOT_SCREENS + "| Desk receipt | Other | F-FEE-01 | At the desk | User |\n")
        self.assertEqual(self.problems(), [
            ("OPEN", "Accountant's menu has SCR-FEE-01, but Accountant can't open it")])

    def test_a_removed_screen_is_history(self):
        self.project()
        old = screen_file("SCR-FEE-03", "Old Waivers", "F-FEE-02", "FeePayment", "Director",
                          source="❌ Removed: merged into SCR-FEE-01")
        files = {self.LIST: self.list_screen(), self.RULES: self.rules_screen(), "SCR-FEE-03-old-waivers.md": old}
        self.screens(files=files)
        self.assertEqual(self.problems(), [])
        self.screens(files=files, menus=MENUS + "- Old: Old Waivers (SCR-FEE-03)\n")
        self.assertEqual(self.problems(), [("SCREEN", "Director's menu has SCR-FEE-03, which was removed")])

    def test_a_question_about_a_screen_needs_the_screen_to_name_it(self):
        self.project()
        self.questions("| Q-01 | Show the receipt number? | Layout | SCR-FEE-01 | Director | 🟢 Low "
                       "| ⏳ Pending | — | Step 4 |\n")
        self.screens()
        self.assertEqual(self.problems(), [
            ("ONE-WAY", "Q-01 names SCR-FEE-01, but SCR-FEE-01 (screens/%s:1) doesn't name Q-01" % self.LIST)])
        self.screens(files={self.LIST: self.list_screen(more="## 10. Open Questions\n- Q-01: Show the "
                                                             "receipt number?\n"),
                            self.RULES: self.rules_screen()})
        self.assertEqual(self.problems(), [])

    def test_screens_link_both_ways_in_navigation(self):
        self.project()
        nav = "## 8. Navigation\n- Comes from: %s\n- Goes to: %s\n"
        files = {self.LIST: self.list_screen(more=nav % ("the menu (Fees)", "SCR-FEE-02 Fee Rules (Rules)")),
                 self.RULES: self.rules_screen(more=nav % ("the menu (Fees)", "—"))}
        self.screens(files=files)
        rules_file = "screens/" + self.RULES
        list_file = "screens/" + self.LIST
        self.assertEqual(self.problems(), [
            ("NAV", "SCR-FEE-01's Goes to names SCR-FEE-02, but SCR-FEE-02's Comes from (%s) doesn't "
                    "name SCR-FEE-01" % rules_file)])
        files[self.RULES] = self.rules_screen(more=nav % ("the menu, SCR-FEE-01 Fee Payment List", "—"))
        self.screens(files=files)
        self.assertEqual(self.problems(), [])
        files[self.RULES] = self.rules_screen(more=nav % ("the menu, SCR-FEE-01", "SCR-FEE-01 (Back)"))
        self.screens(files=files)
        self.assertEqual(self.problems(), [
            ("NAV", "SCR-FEE-02's Goes to names SCR-FEE-01, but SCR-FEE-01's Comes from (%s) doesn't "
                    "name SCR-FEE-02" % list_file)])

    def test_assumed_is_only_for_assumed_questions(self):
        self.base()
        self.write("domain/glossary.md", "# Glossary\n\n> Step 1 · Last updated: 11-Dec-2026\n\n"
                   "| Word | Meaning | Source |\n|----|----|----|\n"
                   "| Late fee | ₹100 a week | Assumed (Q-01) |\n")
        self.assertEqual(self.problems(), [
            ("ASSUMED", "Assumed (Q-01) is written here, but Q-01 is still ⏳ Pending: write "
                        "(not decided: Q-01)")])
        self.write("requirements/open-questions.md", QUESTIONS_HEAD
                   + "| Q-01 | Part weeks? | Money | F-FEE-01 | Director | 🟡 Medium | 🟠 Assumed | — "
                     "| Step 2 |\n")
        self.assertEqual(self.problems(), [])


if __name__ == "__main__":
    unittest.main()
