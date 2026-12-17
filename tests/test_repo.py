"""Checks on the repository itself: skill format, hard rules for README and skill, scripts."""

import ast
import os
import re
import sys
import unittest

from helpers import CLEAN_EXAMPLES, DEMO, EXAMPLES, ROOT, SCRIPTS, SKILL

ALLOWED_FRONTMATTER = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
BANNED_IN_DOCS = re.compile(r"(?<!\w)(free|guarantee|guaranteed)(?!\w)", re.IGNORECASE)
EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U00002B00-\U00002BFF\U0000FE0F\U0000200D]"
)
TEXT_SUFFIXES = (".md", ".py", ".yml", ".yaml", ".json", ".csv", ".env", ".txt")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def frontmatter(text):
    """Parse the simple YAML frontmatter used in SKILL.md (top-level keys only)."""
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return None
    data = {}
    for line in match.group(1).splitlines():
        if line and not line.startswith((" ", "\t", "#")):
            key, _, value = line.partition(":")
            data[key.strip()] = value.strip()
    return data


def repo_files(*parts):
    base = os.path.join(ROOT, *parts)
    for current, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for name in files:
            yield os.path.join(current, name)


class SkillFormatTestCase(unittest.TestCase):
    """Agent Skills specification: https://agentskills.io/specification"""

    def setUp(self):
        self.text = read(os.path.join(SKILL, "SKILL.md"))
        self.meta = frontmatter(self.text)

    def test_frontmatter_exists_with_allowed_keys(self):
        self.assertIsNotNone(self.meta)
        self.assertTrue(set(self.meta) <= ALLOWED_FRONTMATTER, set(self.meta) - ALLOWED_FRONTMATTER)

    def test_name(self):
        name = self.meta["name"]
        self.assertEqual(name, os.path.basename(SKILL))
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)

    def test_description(self):
        description = self.meta["description"]
        self.assertTrue(1 <= len(description) <= 1024, len(description))
        for word in ("CLAUDE.md", "AGENTS.md", ".cursorrules", "audit"):
            self.assertIn(word, description)

    def test_router_is_short_and_links_every_reference(self):
        self.assertLessEqual(len(self.text.splitlines()), 150)
        for name in ("principles", "write", "audit", "enforce", "review"):
            self.assertIn("references/%s.md" % name, self.text)
            self.assertTrue(os.path.isfile(os.path.join(SKILL, "references", name + ".md")))

    def test_template_is_short(self):
        lines = read(os.path.join(SKILL, "templates", "HOUSE-RULES.md")).splitlines()
        self.assertLessEqual(len(lines), 120)


class HardRulesTestCase(unittest.TestCase):
    def test_no_banned_words_in_readme_and_skill(self):
        paths = [os.path.join(ROOT, "README.md")] + list(repo_files("skills"))
        for path in paths:
            if not path.endswith(TEXT_SUFFIXES):
                continue
            for number, line in enumerate(read(path).splitlines(), start=1):
                with self.subTest(file=os.path.relpath(path, ROOT), line=number):
                    self.assertIsNone(BANNED_IN_DOCS.search(line), line)

    def test_no_emojis(self):
        for path in repo_files():
            if not path.endswith(TEXT_SUFFIXES):
                continue
            match = EMOJI.search(read(path))
            self.assertIsNone(match, "%s contains %r" % (os.path.relpath(path, ROOT), match and match.group(0)))

    def test_examples_are_marked_fictional(self):
        for name in CLEAN_EXAMPLES + ("demo-project",):
            text = read(os.path.join(EXAMPLES, name, "HOUSE-RULES.md"))
            head = "\n".join(text.splitlines()[:5])
            self.assertIn("Fictional example", head, name)

    def test_audit_example_exists(self):
        text = read(os.path.join(DEMO, "AUDIT-EXAMPLE.md"))
        self.assertRegex(text, r"\d+ findings in \d+ files")


class ScriptsTestCase(unittest.TestCase):
    NETWORK_MODULES = {"socket", "urllib", "http", "ftplib", "smtplib", "requests", "ssl", "asyncio"}
    WRITE_CALLS = {"remove", "unlink", "rename", "replace", "rmdir", "removedirs", "makedirs", "mkdir",
                   "rmtree", "move", "copy", "copyfile", "write_text", "write_bytes", "chmod"}

    def scripts(self):
        return [os.path.join(SCRIPTS, n) for n in sorted(os.listdir(SCRIPTS)) if n.endswith(".py")]

    def test_python_39_syntax(self):
        for path in self.scripts():
            with self.subTest(script=os.path.basename(path)):
                ast.parse(read(path), filename=path, feature_version=(3, 9))

    def test_standard_library_only_and_no_network(self):
        local = {os.path.basename(p)[:-3] for p in self.scripts()}
        stdlib = getattr(sys, "stdlib_module_names", None)
        for path in self.scripts():
            tree = ast.parse(read(path))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [(node.module or "").split(".")[0]]
                for name in names:
                    with self.subTest(script=os.path.basename(path), module=name):
                        self.assertNotIn(name, self.NETWORK_MODULES)
                        if stdlib is not None and name not in local:
                            self.assertIn(name, stdlib)

    def test_scripts_never_write(self):
        for path in self.scripts():
            tree = ast.parse(read(path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                func = node.func
                name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
                owner = getattr(getattr(func, "value", None), "id", None)
                with self.subTest(script=os.path.basename(path), line=node.lineno):
                    if isinstance(func, ast.Name) or owner in ("os", "shutil") or name.startswith("write_"):
                        self.assertNotIn(name, self.WRITE_CALLS)
                    if name == "open":
                        modes = [a for a in node.args[1:2]] + [k.value for k in node.keywords if k.arg == "mode"]
                        for mode in modes:
                            self.assertIsInstance(mode, ast.Constant)
                            self.assertFalse(set(mode.value) & set("wax+"), mode.value)


if __name__ == "__main__":
    unittest.main()
