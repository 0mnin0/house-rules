#!/usr/bin/env python3
"""Lint a HOUSE-RULES.md file.

Checks that the file has the required sections, a "Last changed" date, no
leftover [PLACEHOLDER] text, a sane length, an owner for every approval, a
valid `house-rules-checks` JSON block whose source files exist, and reports
how many checkable rules have an automatic check.

Read-only: this script never writes or changes any file.
Standard library only, Python 3.9+, no network access.

Exit codes: 0 = no findings, 1 = findings, 2 = error (bad arguments,
unreadable file).
"""

import argparse
import datetime
import glob
import json
import os
import re
import sys

MAX_LINES = 150

# Section key -> accepted heading titles (lowercase, without numbering).
REQUIRED_SECTIONS = {
    "conflict order": ("conflict order", "conflict rules", "order of precedence"),
    "one source per fact": ("one source per fact", "sources of truth", "single source per fact"),
    "never publish": ("never publish", "never published", "what is never published"),
    "approvals": ("approvals", "approval rules"),
    "data and secrets": ("data and secrets", "data & secrets"),
    "stop and ask": ("stop and ask",),
    "self-check": ("self-check", "self check", "before you finish"),
    "checks": ("checks",),
    "changelog": ("changelog", "change log"),
}

CHECKS_KEYS = {"sources", "money_pattern", "banned_words", "secret_scan", "ignore_paths"}
MONEY_SOURCE_KEY = "prices"

# Placeholders are capital letters inside square brackets, e.g. [OWNER] or
# [PRICE FILE]. Markdown links like [text](url) are not placeholders.
PLACEHOLDER_RE = re.compile(r"\[([A-Z][A-Z0-9 _./\-]+)\](?![(\[:])")
LAST_CHANGED_RE = re.compile(r"Last changed:\s*\**\s*(\S+)", re.IGNORECASE)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(```+|~~~+)\s*([\w\-]*)")
TAG_RE = re.compile(r"`(auto:\s*[a-z][\w.\-]*|checkable)`")
EMPTY_OWNER = {"", "-", "--", "?", "tbd", "tba", "n/a", "na", "none", "nobody", "todo"}


class LintError(Exception):
    """Raised for problems that stop the lint run (exit code 2)."""


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        raise LintError("file not found: %s" % path)
    except IsADirectoryError:
        raise LintError("expected a file, got a directory: %s" % path)
    except UnicodeDecodeError:
        raise LintError("file is not valid UTF-8 text: %s" % path)
    except OSError as exc:
        raise LintError("cannot read %s: %s" % (path, exc))


def normalize_heading(title):
    title = re.sub(r"^[\d.\s)]+", "", title)  # strip "1." or "2)" numbering
    title = title.strip().strip("*_").strip().lower()
    return title


def split_sections(lines):
    """Return list of (title, start_line_no, body_lines) for level-2 headings.

    Headings inside fenced code blocks are ignored. Line numbers are 1-based.
    """
    sections = []
    current = None
    in_fence = False
    for number, line in enumerate(lines, start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
        if not in_fence:
            match = HEADING_RE.match(line)
            if match and len(match.group(1)) == 2:
                current = (normalize_heading(match.group(2)), number, [])
                sections.append(current)
                continue
        if current is not None:
            current[2].append((number, line))
    return sections


def find_section(sections, key):
    names = REQUIRED_SECTIONS.get(key, (key,))
    for title, number, body in sections:
        for name in names:
            if title == name or title.startswith(name + " ") or title.startswith(name + ":"):
                return title, number, body
    return None


def extract_checks_block(lines):
    """Find the ```house-rules-checks fenced block.

    Returns (start_line, json_text) or (None, None) if there is no block.
    Raises LintError if there is more than one block or it is not closed.
    """
    blocks = []
    index = 0
    while index < len(lines):
        match = FENCE_RE.match(lines[index])
        if match and match.group(2) == "house-rules-checks":
            fence = match.group(1)
            start = index + 1
            body = []
            index += 1
            closed = False
            while index < len(lines):
                if lines[index].strip().startswith(fence[0] * len(fence)) and lines[index].strip().strip(fence[0]) == "":
                    closed = True
                    break
                body.append(lines[index])
                index += 1
            if not closed:
                raise LintError("house-rules-checks block starting on line %d is never closed" % start)
            blocks.append((start, "\n".join(body)))
        index += 1
    if len(blocks) > 1:
        raise LintError("found %d house-rules-checks blocks; use exactly one" % len(blocks))
    if not blocks:
        return None, None
    return blocks[0]


def parse_checks(json_text):
    """Parse and validate the JSON of a checks block.

    Returns (config, problems) where problems is a list of strings. The config
    always contains every key with a safe default.
    """
    problems = []
    try:
        raw = json.loads(json_text)
    except json.JSONDecodeError as exc:
        return None, ["checks block is not valid JSON: %s (line %d of the block)" % (exc.msg, exc.lineno)]
    if not isinstance(raw, dict):
        return None, ["checks block must be a JSON object"]
    for key in sorted(set(raw) - CHECKS_KEYS):
        problems.append("unknown key in checks block: %r (allowed: %s)" % (key, ", ".join(sorted(CHECKS_KEYS))))
    config = {
        "sources": {},
        "money_pattern": False,
        "banned_words": [],
        "secret_scan": False,
        "ignore_paths": [],
    }
    sources = raw.get("sources", {})
    if not isinstance(sources, dict):
        problems.append("'sources' must be an object mapping a fact to a list of files")
    else:
        for fact, files in sources.items():
            if isinstance(files, str):
                files = [files]
            if not isinstance(files, list) or not files or not all(isinstance(f, str) and f.strip() for f in files):
                problems.append("'sources.%s' must be a non-empty list of file paths" % fact)
                continue
            config["sources"][fact] = files
    for key in ("money_pattern", "secret_scan"):
        value = raw.get(key, False)
        if not isinstance(value, bool):
            problems.append("'%s' must be true or false" % key)
        else:
            config[key] = value
    for key in ("banned_words", "ignore_paths"):
        value = raw.get(key, [])
        if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
            problems.append("'%s' must be a list of non-empty strings" % key)
        else:
            config[key] = value
    if config["money_pattern"] and MONEY_SOURCE_KEY not in config["sources"]:
        problems.append(
            "'money_pattern' is on but 'sources' has no '%s' entry; money amounts would be "
            "flagged in every file" % MONEY_SOURCE_KEY
        )
    return config, problems


def load_checks(rules_path):
    """Read a rules file and return its parsed checks config.

    Raises LintError if the file cannot be read, has no block, or the block is
    invalid. Used by house_rules_scan.py.
    """
    lines = read_text(rules_path).splitlines()
    start, text = extract_checks_block(lines)
    if start is None:
        raise LintError("no ```house-rules-checks block found in %s" % rules_path)
    config, problems = parse_checks(text)
    if config is None or problems:
        raise LintError("invalid checks block in %s: %s" % (rules_path, "; ".join(problems)))
    return config


def path_exists(base_dir, pattern):
    full = os.path.join(base_dir, pattern)
    if any(ch in pattern for ch in "*?["):
        return bool(glob.glob(full, recursive=True))
    return os.path.exists(full)


def parse_table(body):
    """Return (header_cells, [(line_no, cells), ...]) of the first table in a section."""
    rows = []
    header = None
    for number, line in body:
        stripped = line.strip()
        if not stripped.startswith("|"):
            if header is not None:
                break
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append((number, cells))
    return header, rows


def check_approvals(section, findings):
    title, number, body = section
    header, rows = parse_table(body)
    if header is None:
        findings.append(make(number, "approval-owner", "Approvals section has no table, so owners cannot be checked"))
        return
    owner_col = None
    for i, name in enumerate(header):
        if any(word in name for word in ("who approves", "approver", "owner", "approved by")):
            owner_col = i
            break
    if owner_col is None:
        findings.append(make(number, "approval-owner", "Approvals table has no 'Who approves' column"))
        return
    if not rows:
        findings.append(make(number, "approval-owner", "Approvals table has no rows"))
    for line_no, cells in rows:
        action = cells[0] if cells else ""
        owner = cells[owner_col] if owner_col < len(cells) else ""
        if owner.strip().strip("*_").lower() in EMPTY_OWNER or PLACEHOLDER_RE.fullmatch(owner.strip()):
            findings.append(make(line_no, "approval-owner", "approval %r has no owner" % action))


def make(line, rule, message, severity="error"):
    return {"line": line, "rule": rule, "severity": severity, "message": message}


def collect_tags(lines):
    """Return (auto_tags, checkable_lines) found outside code blocks."""
    auto = []
    checkable = []
    in_fence = False
    for number, line in enumerate(lines, start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for tag in TAG_RE.findall(line):
            if tag == "checkable":
                checkable.append(number)
            else:
                auto.append((number, tag.split(":", 1)[1].strip()))
    return auto, checkable


def auto_tag_problem(target, config):
    """Return a message if an `auto: X` tag points at a check that is not set up."""
    if target == "external":
        return None
    if config is None:
        return "rule says `auto: %s` but there is no valid checks block" % target
    if target == "money_pattern":
        return None if config["money_pattern"] else "rule says `auto: money_pattern` but money_pattern is off"
    if target == "secret_scan":
        return None if config["secret_scan"] else "rule says `auto: secret_scan` but secret_scan is off"
    if target == "banned_words":
        return None if config["banned_words"] else "rule says `auto: banned_words` but banned_words is empty"
    if target.startswith("sources."):
        fact = target.split(".", 1)[1]
        if fact not in config["sources"]:
            return "rule says `auto: %s` but sources has no %r entry" % (target, fact)
        if fact == MONEY_SOURCE_KEY and not config["money_pattern"]:
            return "rule says `auto: %s` but money_pattern is off, so nothing checks it" % target
        return None
    return "unknown check %r in `auto:` tag (use money_pattern, banned_words, secret_scan, sources.<fact> or external)" % target


def lint(path):
    text = read_text(path)
    lines = text.splitlines()
    base_dir = os.path.dirname(os.path.abspath(path))
    findings = []

    sections = split_sections(lines)
    for key in REQUIRED_SECTIONS:
        if find_section(sections, key) is None:
            findings.append(make(0, "required-section", "missing required section: ## %s" % key.capitalize()))

    match = LAST_CHANGED_RE.search(text)
    if not match:
        findings.append(make(0, "last-changed", "no 'Last changed: YYYY-MM-DD' line"))
    else:
        line_no = text[: match.start()].count("\n") + 1
        value = match.group(1).strip("*_,.")
        try:
            datetime.date.fromisoformat(value)
        except ValueError:
            findings.append(make(line_no, "last-changed", "'Last changed' needs a date as YYYY-MM-DD, found %r" % value))

    for number, line in enumerate(lines, start=1):
        for placeholder in PLACEHOLDER_RE.findall(line):
            findings.append(make(number, "placeholder", "leftover placeholder [%s]" % placeholder))

    if len(lines) > MAX_LINES:
        findings.append(make(len(lines), "length", "file has %d lines; keep it under %d so it reads in under two minutes" % (len(lines), MAX_LINES), "warning"))

    approvals = find_section(sections, "approvals")
    if approvals is not None:
        check_approvals(approvals, findings)

    config = None
    try:
        start, block = extract_checks_block(lines)
    except LintError as exc:
        findings.append(make(0, "checks-block", str(exc)))
        start, block = None, None
    else:
        if start is None:
            findings.append(make(0, "checks-block", "no ```house-rules-checks block found"))
    if block is not None:
        config, problems = parse_checks(block)
        for problem in problems:
            findings.append(make(start, "checks-block", problem))
        if config is not None:
            for fact, files in config["sources"].items():
                for name in files:
                    if PLACEHOLDER_RE.search(name):
                        continue  # already reported as a placeholder
                    if not path_exists(base_dir, name):
                        findings.append(make(start, "source-missing", "source file for %r does not exist: %s" % (fact, name)))

    auto, checkable = collect_tags(lines)
    for number, target in auto:
        problem = auto_tag_problem(target, config)
        if problem:
            findings.append(make(number, "check-tag", problem))
    covered = len(auto)
    total = covered + len(checkable)

    findings.sort(key=lambda f: (f["line"], f["rule"]))
    return {
        "file": path,
        "lines": len(lines),
        "findings": findings,
        "coverage": {"checked": covered, "checkable": total},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="house_rules_lint.py",
        description="Lint a HOUSE-RULES.md file. Read-only; never changes files.",
        epilog="Exit codes: 0 = no findings, 1 = findings, 2 = error.",
    )
    parser.add_argument("rules_file", help="path to HOUSE-RULES.md")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    try:
        result = lint(args.rules_file)
    except LintError as exc:
        if args.json:
            print(json.dumps({"file": args.rules_file, "error": str(exc)}, indent=2))
        else:
            print("error: %s" % exc, file=sys.stderr)
        return 2

    findings = result["findings"]
    coverage = result["coverage"]
    coverage_text = "%d of %d checkable rules have an automatic check." % (coverage["checked"], coverage["checkable"])
    if args.json:
        result["summary"] = "%d findings" % len(findings)
        result["coverage_text"] = coverage_text
        print(json.dumps(result, indent=2))
    else:
        for f in findings:
            print("%s:%d:%s:%s: %s" % (args.rules_file, f["line"], f["rule"], f["severity"], f["message"]))
        print("%d findings in %s (%d lines). %s" % (len(findings), args.rules_file, result["lines"], coverage_text))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
