"""Shared paths and helpers for the tests."""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "house-rules")
SCRIPTS = os.path.join(SKILL, "scripts")
LINT = os.path.join(SCRIPTS, "house_rules_lint.py")
SCAN = os.path.join(SCRIPTS, "house_rules_scan.py")
EXAMPLES = os.path.join(ROOT, "examples")
CLEAN_EXAMPLES = ("agency", "online-shop", "saas")
DEMO = os.path.join(EXAMPLES, "demo-project")

if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def run(script, *args):
    """Run a script with the current Python and return (exit_code, stdout, stderr)."""
    proc = subprocess.run(
        [sys.executable, script] + list(args),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        encoding="utf-8",
    )
    return proc.returncode, proc.stdout, proc.stderr


VALID_RULES = """# House rules for AI agents at Testco

Last changed: 2026-01-31 by Test Owner. Read in under two minutes.

## Conflict order

1. The law.
2. This file.

## One source per fact

- Money amounts appear only in prices.md. `auto: sources.prices`
- Quotes only from reviews.md. `checkable`

## Never publish

- Banned words: shiny. `auto: banned_words`

## Approvals

| Action | Who approves | How |
|---|---|---|
| Publish a page | Test Owner | Chat |

## Data and secrets

- No secrets in files. `auto: secret_scan`

## Stop and ask

- When unsure.

## Self-check

- [ ] Done.

## Checks

```house-rules-checks
{
  "sources": {"prices": ["prices.md"], "reviews": ["reviews.md"]},
  "money_pattern": true,
  "banned_words": ["shiny"],
  "secret_scan": true,
  "ignore_paths": ["skip/"]
}
```

## Changelog

| Date | Change | Who |
|---|---|---|
| 2026-01-31 | First version | Test Owner |
"""


def write_project(directory, rules_text=VALID_RULES, files=None):
    """Write a rules file plus source files into directory; return the rules path."""
    defaults = {"prices.md": "Basic plan: EUR 10\n", "reviews.md": "> Nice.\n"}
    defaults.update(files or {})
    for name, content in defaults.items():
        path = os.path.join(directory, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        mode = "wb" if isinstance(content, bytes) else "w"
        with open(path, mode) as handle:
            handle.write(content)
    rules = os.path.join(directory, "HOUSE-RULES.md")
    with open(rules, "w", encoding="utf-8") as handle:
        handle.write(rules_text)
    return rules
