#!/usr/bin/env python3
"""Scan a project against the checks block of a HOUSE-RULES.md file.

Reads the ```house-rules-checks JSON block and reports:
  - money amounts outside the files listed under sources.prices (money_pattern)
  - banned words, whole word, case-insensitive (banned_words)
  - common secret patterns, always masked in the output (secret_scan)

Skips ignore_paths, the rules file itself, this skill's own folder, .git and
similar folders, binary files and files larger than 1 MB.

Read-only: this script never writes or changes any file.
Standard library only, Python 3.9+, no network access.

Output: one line per finding as file:line:rule:finding, or JSON with --json.
Exit codes: 0 = no findings, 1 = findings, 2 = error.
"""

import argparse
import fnmatch
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from house_rules_lint import MONEY_SOURCE_KEY, LintError, load_checks  # noqa: E402

MAX_BYTES = 1024 * 1024
# The skill folder itself (templates, references) is never part of the work being scanned.
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", ".tox"}

CURRENCY_CODES = r"(?:EUR|USD|GBP|CHF|CAD|AUD)"
NUMBER = r"\d(?:[\d.,']*\d)?"
MONEY_RES = [
    # symbol or code before the number: $49, € 1.200,00, EUR 59
    re.compile(r"(?:[$€£]|\b" + CURRENCY_CODES + r"\b)\s?" + NUMBER),
    # number before the symbol or code: 49 €, 59,90 EUR
    re.compile(r"\b" + NUMBER + r"\s?(?:[€£]|" + CURRENCY_CODES + r"\b)"),
    # number with a currency word: 49 euros, 10 dollars
    re.compile(r"\b" + NUMBER + r"\s?(?:euros?|dollars?|pounds? sterling|francs?)\b", re.IGNORECASE),
]
SHELL_ARG_RE = re.compile(r"^\$\d$")  # $1 .. $9 in shell scripts are not money

SECRET_RES = [
    ("private key", re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY(?: BLOCK)?-----")),
    ("AWS access key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})\b")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("Stripe key", re.compile(r"\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("API key (sk- format)", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}")),
]
ASSIGN_RE = re.compile(
    r"(?i)(?<![a-z])(password|passwd|pwd|secret|client_secret|api_key|apikey|access_token|auth_token)(?![a-z])"
    r"[\"']?\s*[:=]\s*(?:\"([^\"\n]*)\"|'([^'\n]*)'|([^\s\"'`,;#]+))"
)
NOT_A_VALUE = {"", "null", "none", "nil", "true", "false", "required", "optional", "string", "your-password", "xxx"}


def mask(value):
    """Show at most the first 4 characters of a secret; never the whole value."""
    value = value.strip()
    visible = min(4, len(value) // 4)
    return "%s%s (%d chars, masked)" % (value[:visible], "*" * 8, len(value))


def looks_like_reference(value):
    """True for values that point to a secret instead of containing one."""
    if value.lower() in NOT_A_VALUE or len(value) < 4:
        return True
    if value[0] in "${<%*" or value.startswith("[") or set(value) <= {"*", "x", "X", "."}:
        return True
    if re.match(r"^(?:os\.|process\.env|env\.|ENV\[|getenv|secrets\.)", value):
        return True
    if re.match(r"^[A-Za-z_][\w.]*\(", value):  # function call
        return True
    return False


def rel(path, rules_dir, root):
    path = os.path.abspath(path)
    for base in (rules_dir, root):
        if path == base or path.startswith(base.rstrip(os.sep) + os.sep):
            return os.path.relpath(path, base).replace(os.sep, "/")
    return path.replace(os.sep, "/")


def matches_any(rel_path, patterns):
    for pattern in patterns:
        pattern = pattern.strip()
        if pattern.startswith("./"):
            pattern = pattern[2:]
        folder = pattern.rstrip("/")
        if fnmatch.fnmatch(rel_path, pattern) or rel_path.startswith(folder + "/"):
            return True
    return False


def is_binary(path):
    try:
        with open(path, "rb") as handle:
            return b"\0" in handle.read(8192)
    except OSError:
        return True


def iter_files(root):
    if os.path.isfile(root):
        yield root
        return
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            yield os.path.join(current, name)


def overlaps(start, end, spans):
    return any(start < e and s < end for s, e in spans)


def scan_line(line, config, money_allowed, banned_res):
    """Return a list of (rule, finding_text) for one line of text."""
    hits = []
    if config["money_pattern"] and not money_allowed:
        spans = []
        for regex in MONEY_RES:
            for match in regex.finditer(line):
                text = match.group(0).strip()
                if SHELL_ARG_RE.match(text) or overlaps(match.start(), match.end(), spans):
                    continue
                spans.append((match.start(), match.end()))
                hits.append(("money_pattern", "money amount %r outside the price source" % text))
    for _word, regex in banned_res:
        for match in regex.finditer(line):
            hits.append(("banned_words", "banned word %r" % match.group(0)))
    if config["secret_scan"]:
        spans = []
        for label, regex in SECRET_RES:
            for match in regex.finditer(line):
                if overlaps(match.start(), match.end(), spans):
                    continue
                spans.append((match.start(), match.end()))
                shown = "BEGIN ... PRIVATE KEY block" if label == "private key" else mask(match.group(0))
                hits.append(("secret_scan", "%s: %s" % (label, shown)))
        for match in ASSIGN_RE.finditer(line):
            group = next(i for i in (2, 3, 4) if match.group(i) is not None)
            value = match.group(group).strip()
            if looks_like_reference(value) or overlaps(match.start(group), match.end(group), spans):
                continue
            spans.append((match.start(group), match.end(group)))
            hits.append(("secret_scan", "%s with a value: %s" % (match.group(1), mask(value))))
    return hits


def scan(rules_path, target):
    if not os.path.exists(target):
        raise LintError("path not found: %s" % target)
    config = load_checks(rules_path)
    rules_abs = os.path.abspath(rules_path)
    rules_dir = os.path.dirname(rules_abs)
    root = os.path.abspath(target if os.path.isdir(target) else os.path.dirname(target))
    price_files = config["sources"].get(MONEY_SOURCE_KEY, [])
    banned_res = [
        (word, re.compile(r"(?<!\w)" + re.escape(word.strip()) + r"(?!\w)", re.IGNORECASE))
        for word in config["banned_words"]
    ]

    findings = []
    scanned = 0
    skipped = {"ignored": 0, "binary": 0, "too_large": 0}
    for path in iter_files(target):
        absolute = os.path.abspath(path)
        if absolute == rules_abs or absolute.startswith(SKILL_DIR + os.sep):
            continue
        rel_path = rel(absolute, rules_dir, root)
        if matches_any(rel_path, config["ignore_paths"]):
            skipped["ignored"] += 1
            continue
        try:
            size = os.path.getsize(absolute)
        except OSError:
            continue
        if size > MAX_BYTES:
            skipped["too_large"] += 1
            continue
        if is_binary(absolute):
            skipped["binary"] += 1
            continue
        try:
            with open(absolute, "r", encoding="utf-8", errors="replace") as handle:
                lines = handle.read().splitlines()
        except OSError as exc:
            raise LintError("cannot read %s: %s" % (path, exc))
        scanned += 1
        money_allowed = matches_any(rel_path, price_files)
        for number, line in enumerate(lines, start=1):
            for rule, text in scan_line(line, config, money_allowed, banned_res):
                findings.append({"file": rel_path, "line": number, "rule": rule, "finding": text})
    files_with_findings = len({f["file"] for f in findings})
    return {
        "rules_file": rules_path,
        "path": target,
        "files_scanned": scanned,
        "skipped": skipped,
        "findings": findings,
        "summary": "%d findings in %d files" % (len(findings), files_with_findings),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="house_rules_scan.py",
        description="Scan a project against the house-rules-checks block of a HOUSE-RULES.md. "
        "Read-only; never changes files. Secrets are always masked.",
        epilog="Exit codes: 0 = no findings, 1 = findings, 2 = error.",
    )
    parser.add_argument("rules_file", help="path to HOUSE-RULES.md")
    parser.add_argument("path", help="file or folder to scan")
    parser.add_argument("--json", action="store_true", help="print the result as JSON (for CI)")
    args = parser.parse_args(argv)

    try:
        result = scan(args.rules_file, args.path)
    except LintError as exc:
        if args.json:
            print(json.dumps({"rules_file": args.rules_file, "path": args.path, "error": str(exc)}, indent=2))
        else:
            print("error: %s" % exc, file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for f in result["findings"]:
            print("%s:%d:%s:%s" % (f["file"], f["line"], f["rule"], f["finding"]))
        print("%s (%d files scanned)." % (result["summary"], result["files_scanned"]))
    return 1 if result["findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
