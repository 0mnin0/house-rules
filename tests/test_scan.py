"""Tests for house_rules_scan.py: demo violations, clean examples, masking, exit codes."""

import json
import os
import tempfile
import unittest

from helpers import CLEAN_EXAMPLES, DEMO, EXAMPLES, SCAN, run, write_project

import house_rules_scan

# Every violation planted in examples/demo-project that a script can find.
# Two more are planted on purpose that need judgment (an invented review in
# site/home.md and an unapproved send step in process/newsletter.md); the
# scanner cannot see those, the audit finds them by reading.
DEMO_EXPECTED = {
    ("site/home.md", 8, "money_pattern"),
    ("site/faq.md", 7, "money_pattern"),
    ("site/about.md", 6, "banned_words"),
    ("config/site.env", 6, "secret_scan"),
    ("config/site.env", 7, "secret_scan"),
}
FAKE_KEY = "sk-test-FAKE0000DEMO0000NOTREAL0000"
FAKE_PASSWORD = "demo-not-a-real-password"


class DemoProjectTestCase(unittest.TestCase):
    def setUp(self):
        self.result = house_rules_scan.scan(os.path.join(DEMO, "HOUSE-RULES.md"), DEMO)

    def test_finds_every_planted_violation(self):
        found = {(f["file"], f["line"], f["rule"]) for f in self.result["findings"]}
        self.assertEqual(found, DEMO_EXPECTED)
        self.assertEqual(self.result["summary"], "5 findings in 4 files")

    def test_skips_rules_file_and_ignored_audit(self):
        files = {f["file"] for f in self.result["findings"]}
        self.assertNotIn("HOUSE-RULES.md", files)
        self.assertNotIn("AUDIT-EXAMPLE.md", files)

    def test_price_source_is_allowed(self):
        files = {f["file"] for f in self.result["findings"]}
        self.assertNotIn("data/prices.md", files)

    def test_output_never_contains_full_secrets(self):
        code, out, err = run(SCAN, os.path.join(DEMO, "HOUSE-RULES.md"), DEMO)
        self.assertEqual(code, 1)
        for secret in (FAKE_KEY, FAKE_PASSWORD):
            self.assertNotIn(secret, out + err)
            self.assertNotIn(secret[5:], out + err)
        code, out, _ = run(SCAN, os.path.join(DEMO, "HOUSE-RULES.md"), DEMO, "--json")
        self.assertNotIn(FAKE_KEY, out)
        self.assertNotIn(FAKE_PASSWORD, out)

    def test_json_output(self):
        code, out, _ = run(SCAN, os.path.join(DEMO, "HOUSE-RULES.md"), DEMO, "--json")
        self.assertEqual(code, 1)
        data = json.loads(out)
        self.assertEqual(len(data["findings"]), len(DEMO_EXPECTED))
        self.assertEqual(set(data["findings"][0]), {"file", "line", "rule", "finding"})

    def test_text_output_format(self):
        _, out, _ = run(SCAN, os.path.join(DEMO, "HOUSE-RULES.md"), DEMO)
        self.assertIn("site/about.md:6:banned_words:banned word 'guaranteed'", out.splitlines())


class CleanExamplesTestCase(unittest.TestCase):
    def test_no_false_alarms_in_examples(self):
        for name in CLEAN_EXAMPLES:
            folder = os.path.join(EXAMPLES, name)
            with self.subTest(example=name):
                code, out, _ = run(SCAN, os.path.join(folder, "HOUSE-RULES.md"), folder)
                self.assertEqual(code, 0, out)
                self.assertIn("0 findings in 0 files", out)


class MaskTestCase(unittest.TestCase):
    def test_mask_shows_at_most_four_characters(self):
        for value in ("sk-abcdefghijklmnopqrstuvwxyz", "hunter22", "abcd", "ab"):
            masked = house_rules_scan.mask(value)
            visible = masked.split("*", 1)[0]
            self.assertLessEqual(len(visible), 4)
            self.assertLessEqual(len(visible), len(value) // 4)
            self.assertNotIn(value, masked)
            self.assertIn("masked", masked)

    def test_mask_keeps_length(self):
        self.assertIn("(28 chars, masked)", house_rules_scan.mask("x" * 28))


class ScannerRulesTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def scan_files(self, files):
        rules = write_project(self.tmp.name, files=files)
        return house_rules_scan.scan(rules, self.tmp.name)["findings"]

    def test_money_formats(self):
        text = "a $49\nb 59,90 EUR\nc € 1.200\nd 10 dollars\ne GBP 5\n"
        findings = self.scan_files({"page.md": text})
        self.assertEqual([f["line"] for f in findings if f["rule"] == "money_pattern"], [1, 2, 3, 4, 5])

    def test_not_money(self):
        text = "echo $1 and $HOME\nversion 2.0\nwe have 12 mats\n2026-01-31\n"
        self.assertEqual(self.scan_files({"page.md": text}), [])

    def test_banned_words_whole_word_and_case_insensitive(self):
        text = "So SHINY.\nshinyness\nunshiny\nnot-shiny-at-all\n"
        lines = [f["line"] for f in self.scan_files({"page.md": text}) if f["rule"] == "banned_words"]
        self.assertEqual(lines, [1, 4])

    def test_secret_patterns(self):
        text = "\n".join([
            "-----BEGIN RSA PRIVATE KEY-----",
            "aws = AKIA" + "ABCDEFGHIJKLMNOP",
            "token: ghp_" + "a" * 36,
            "password=" + "correct-horse",
            'db_password: "' + "s3cret-value" + '"',
            "password = os.environ['DB']",
            "password=${DB_PASSWORD}",
            "secret: <your secret>",
        ])
        findings = [f for f in self.scan_files({"app.cfg": text}) if f["rule"] == "secret_scan"]
        self.assertEqual([f["line"] for f in findings], [1, 2, 3, 4, 5])
        joined = " ".join(f["finding"] for f in findings)
        for raw in ("ABCDEFGHIJKLMNOP", "a" * 36, "correct-horse", "s3cret-value"):
            self.assertNotIn(raw, joined)

    def test_ignore_paths_binary_and_large_files(self):
        files = {
            "skip/page.md": "shiny\n",
            "image.bin": b"\x00\x01shiny",
            "big.md": "shiny\n" * 200000,
            "ok.md": "fine\n",
        }
        rules = write_project(self.tmp.name, files=files)
        result = house_rules_scan.scan(rules, self.tmp.name)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["skipped"], {"ignored": 1, "binary": 1, "too_large": 1})

    def test_git_folder_is_skipped(self):
        self.assertEqual(self.scan_files({".git/config": "password=hunter2hunter2\n"}), [])


class ExitCodeTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_exit_0_when_clean(self):
        rules = write_project(self.tmp.name)
        code, out, _ = run(SCAN, rules, self.tmp.name)
        self.assertEqual(code, 0, out)

    def test_exit_1_when_findings(self):
        rules = write_project(self.tmp.name, files={"page.md": "shiny\n"})
        code, out, _ = run(SCAN, rules, self.tmp.name)
        self.assertEqual(code, 1)
        self.assertIn("page.md:1:banned_words:", out)

    def test_exit_2_for_missing_path(self):
        rules = write_project(self.tmp.name)
        code, _, err = run(SCAN, rules, os.path.join(self.tmp.name, "missing"))
        self.assertEqual(code, 2)
        self.assertIn("path not found", err)

    def test_exit_2_for_invalid_checks_block(self):
        rules = os.path.join(self.tmp.name, "HOUSE-RULES.md")
        with open(rules, "w") as handle:
            handle.write("# Rules\n\n```house-rules-checks\n{not json}\n```\n")
        code, _, err = run(SCAN, rules, self.tmp.name)
        self.assertEqual(code, 2)
        self.assertIn("invalid checks block", err)

    def test_exit_2_without_checks_block(self):
        rules = os.path.join(self.tmp.name, "HOUSE-RULES.md")
        with open(rules, "w") as handle:
            handle.write("# Rules\n")
        code, _, err = run(SCAN, rules, self.tmp.name)
        self.assertEqual(code, 2)
        self.assertIn("no ```house-rules-checks block", err)

    def test_help(self):
        code, out, _ = run(SCAN, "--help")
        self.assertEqual(code, 0)
        self.assertIn("Exit codes", out)


if __name__ == "__main__":
    unittest.main()
