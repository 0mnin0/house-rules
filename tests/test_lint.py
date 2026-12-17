"""Tests for house_rules_lint.py: each kind of finding, coverage and exit codes."""

import os
import tempfile
import unittest

from helpers import CLEAN_EXAMPLES, DEMO, EXAMPLES, LINT, SKILL, VALID_RULES, run, write_project

import house_rules_lint


class LintTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def lint_text(self, text, files=None):
        path = write_project(self.tmp.name, text, files)
        return house_rules_lint.lint(path)

    def rules_found(self, text, files=None):
        return {f["rule"] for f in self.lint_text(text, files)["findings"]}

    # -- the valid base -----------------------------------------------------
    def test_valid_file_has_no_findings(self):
        result = self.lint_text(VALID_RULES)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["coverage"], {"checked": 3, "checkable": 4})

    # -- one test per kind of finding ---------------------------------------
    def test_missing_required_section(self):
        text = VALID_RULES.replace("## Stop and ask\n", "## Ask first\n")
        findings = self.lint_text(text)["findings"]
        messages = [f["message"] for f in findings if f["rule"] == "required-section"]
        self.assertEqual(len(messages), 1)
        self.assertIn("Stop and ask", messages[0])

    def test_numbered_headings_are_accepted(self):
        text = VALID_RULES.replace("## Conflict order", "## 1. Conflict order")
        self.assertEqual(self.lint_text(text)["findings"], [])

    def test_missing_last_changed(self):
        text = VALID_RULES.replace("Last changed: 2026-01-31 by Test Owner.", "")
        self.assertIn("last-changed", self.rules_found(text))

    def test_last_changed_without_valid_date(self):
        text = VALID_RULES.replace("Last changed: 2026-01-31", "Last changed: last week")
        self.assertIn("last-changed", self.rules_found(text))
        text = VALID_RULES.replace("Last changed: 2026-01-31", "Last changed: 2026-02-31")
        self.assertIn("last-changed", self.rules_found(text))

    def test_leftover_placeholder(self):
        text = VALID_RULES.replace("1. The law.", "1. The law and [CONTRACTS].")
        findings = [f for f in self.lint_text(text)["findings"] if f["rule"] == "placeholder"]
        self.assertEqual(len(findings), 1)
        self.assertIn("[CONTRACTS]", findings[0]["message"])

    def test_links_and_checkboxes_are_not_placeholders(self):
        text = VALID_RULES.replace("1. The law.", "1. The [LAW](https://example.com) and [x] done.")
        self.assertNotIn("placeholder", self.rules_found(text))

    def test_too_long(self):
        text = VALID_RULES + "\n".join("- extra line %d" % i for i in range(120)) + "\n"
        findings = [f for f in self.lint_text(text)["findings"] if f["rule"] == "length"]
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["severity"], "warning")

    def test_approval_without_owner(self):
        text = VALID_RULES.replace("| Publish a page | Test Owner | Chat |", "| Publish a page |  | Chat |")
        self.assertIn("approval-owner", self.rules_found(text))
        text = VALID_RULES.replace("| Publish a page | Test Owner | Chat |", "| Publish a page | TBD | Chat |")
        self.assertIn("approval-owner", self.rules_found(text))

    def test_approvals_without_table(self):
        text = VALID_RULES.replace(
            "| Action | Who approves | How |\n|---|---|---|\n| Publish a page | Test Owner | Chat |",
            "- Publishing needs a yes.",
        )
        self.assertIn("approval-owner", self.rules_found(text))

    def test_invalid_json_in_checks_block(self):
        text = VALID_RULES.replace('"secret_scan": true,', '"secret_scan": true,,')
        findings = [f for f in self.lint_text(text)["findings"] if f["rule"] == "checks-block"]
        self.assertTrue(findings)
        self.assertIn("not valid JSON", findings[0]["message"])

    def test_missing_checks_block(self):
        start = VALID_RULES.index("```house-rules-checks")
        end = VALID_RULES.index("```\n\n## Changelog") + 3
        text = VALID_RULES[:start] + VALID_RULES[end:]
        self.assertIn("checks-block", self.rules_found(text))

    def test_unknown_key_and_wrong_types(self):
        text = VALID_RULES.replace('"secret_scan": true,', '"secret_scan": "yes", "banned_wrods": [],')
        messages = " ".join(f["message"] for f in self.lint_text(text)["findings"])
        self.assertIn("banned_wrods", messages)
        self.assertIn("secret_scan", messages)

    def test_money_pattern_without_price_source(self):
        text = VALID_RULES.replace('"prices": ["prices.md"], ', "")
        messages = " ".join(f["message"] for f in self.lint_text(text)["findings"])
        self.assertIn("no 'prices' entry", messages)

    def test_missing_source_file(self):
        text = VALID_RULES.replace('"reviews.md"]', '"reviews/approved.md"]')
        findings = [f for f in self.lint_text(text)["findings"] if f["rule"] == "source-missing"]
        self.assertEqual(len(findings), 1)
        self.assertIn("reviews/approved.md", findings[0]["message"])

    def test_auto_tag_without_matching_check(self):
        text = VALID_RULES.replace('"banned_words": ["shiny"]', '"banned_words": []')
        self.assertIn("check-tag", self.rules_found(text))
        text = VALID_RULES.replace("`auto: secret_scan`", "`auto: spellcheck`")
        self.assertIn("check-tag", self.rules_found(text))

    def test_coverage_counts_tags(self):
        text = VALID_RULES.replace("`auto: secret_scan`", "`checkable`")
        self.assertEqual(self.lint_text(text)["coverage"], {"checked": 2, "checkable": 4})

    # -- exit codes and CLI -------------------------------------------------
    def test_exit_code_0_for_clean_file(self):
        path = write_project(self.tmp.name)
        code, out, _ = run(LINT, path)
        self.assertEqual(code, 0, out)
        self.assertIn("0 findings", out)
        self.assertIn("3 of 4 checkable rules have an automatic check.", out)

    def test_exit_code_1_for_findings(self):
        path = write_project(self.tmp.name, VALID_RULES.replace("Test Owner", "[OWNER]"))
        code, out, _ = run(LINT, path)
        self.assertEqual(code, 1)
        self.assertIn(":placeholder:", out)

    def test_exit_code_2_for_missing_file(self):
        code, _, err = run(LINT, os.path.join(self.tmp.name, "nope.md"))
        self.assertEqual(code, 2)
        self.assertIn("file not found", err)

    def test_two_checks_blocks_are_a_finding(self):
        block = VALID_RULES[VALID_RULES.index("```house-rules-checks"):VALID_RULES.index("## Changelog")]
        path = write_project(self.tmp.name, VALID_RULES + "\n" + block)
        code, out, _ = run(LINT, path)
        self.assertEqual(code, 1)
        self.assertIn("2 house-rules-checks blocks", out)

    def test_json_output(self):
        import json

        path = write_project(self.tmp.name)
        code, out, _ = run(LINT, path, "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["findings"], [])
        self.assertEqual(data["coverage"], {"checked": 3, "checkable": 4})

    def test_help(self):
        code, out, _ = run(LINT, "--help")
        self.assertEqual(code, 0)
        self.assertIn("Exit codes", out)


class ShippedFilesTestCase(unittest.TestCase):
    def test_examples_pass_the_linter(self):
        for name in CLEAN_EXAMPLES + ("demo-project",):
            path = os.path.join(EXAMPLES, name, "HOUSE-RULES.md")
            with self.subTest(example=name):
                code, out, _ = run(LINT, path)
                self.assertEqual(code, 0, out)

    def test_template_is_flagged_until_filled_in(self):
        path = os.path.join(SKILL, "templates", "HOUSE-RULES.md")
        result = house_rules_lint.lint(path)
        rules = {f["rule"] for f in result["findings"]}
        self.assertIn("placeholder", rules)
        self.assertNotIn("required-section", rules)
        self.assertNotIn("checks-block", rules)

    def test_demo_project_rules_are_valid(self):
        config = house_rules_lint.load_checks(os.path.join(DEMO, "HOUSE-RULES.md"))
        self.assertTrue(config["money_pattern"])
        self.assertTrue(config["secret_scan"])


if __name__ == "__main__":
    unittest.main()
