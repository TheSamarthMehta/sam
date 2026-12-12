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
        self.roles("| F-FEE-01 Late fee | ✅ | ? | | Assumed (Q-01) |\n")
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
            ("ROLE", "Who names Clerk, but roles.md doesn't define it")])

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


if __name__ == "__main__":
    unittest.main()
