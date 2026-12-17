---
name: house-rules
description: Writes, checks and enforces a short rulebook (HOUSE-RULES.md) for the AI agents that work in a company's files. Use when the user wants to write house rules or a rulebook for AI agents, audit existing work (pages, copy, configs, processes) against such rules, find out which rules are only text and which are checked automatically, add checks for them in CI or a pre-commit hook, or review and shorten an existing CLAUDE.md, AGENTS.md, .cursorrules or similar agent instruction file.
license: MIT
metadata:
  author: Armin Mujic
  version: "1.0.0"
---

# House rules

House rules are the business decisions an AI agent cannot work out from the files on its
own: which source is right for a fact, what is never published, what needs whose approval,
and which rule wins in a conflict. This skill writes such a file, checks work against it,
and shows which rules are only text.

Design principle (details in `references/principles.md`): a rulebook holds only what an
agent cannot discover itself. No repo overview, no folder structure, no tech stack. Every
rule that can be checked automatically gets a check.

## Pick a mode

Work out which mode the user wants. If it is not clear, ask one short question. Load only
the reference file for that mode.

| Mode | Use when the user wants to | Load |
|---|---|---|
| write | create a HOUSE-RULES.md through a short interview | `references/write.md` |
| audit | check existing work against a HOUSE-RULES.md | `references/audit.md` |
| enforce | see which rules are checked automatically and add checks | `references/enforce.md` |
| review | rate and shorten an existing CLAUDE.md, AGENTS.md, .cursorrules or HOUSE-RULES.md | `references/review.md` |

Typical requests:

- write: "Write house rules for our agents." "Set up a rulebook for Claude in this project."
- audit: "Check the website copy against our house rules." "Does this folder break any rules?"
- enforce: "Which of our rules are actually checked?" "Add a CI check for our house rules."
- review: "Is our CLAUDE.md any good?" "Shorten our AGENTS.md."

If no HOUSE-RULES.md exists and the user asks for audit or enforce, say so and offer write
mode first.

## Ground rules for every mode

1. **No changes without a yes.** Never create, edit, move or delete a file until the user
   has seen what will change and said yes. Showing a draft in the chat is always fine.
2. **Never show a secret in full.** If you find a key, password or token, show at most its
   first four characters, then mask the rest. Never repeat the full line that holds it.
3. **Verified or suspected.** Mark every finding as `verified` (you can point to a file and
   line that proves it) or `suspected` (it looks wrong but you cannot prove it from the
   files). Never present a suspicion as a fact.
4. **Ask instead of guessing.** If a rule, a source or the user's intent is unclear, ask.
   Never invent facts, numbers, owners or sources to fill a gap.
5. **Stay short.** The rulebook is read before every task. Every line in it costs attention.
6. **Business decisions only.** Politely decline to add repo overviews, folder trees or
   tech stack descriptions to a rulebook, and say why (see `references/principles.md`).

## Files in this skill

Paths are relative to the folder that holds this SKILL.md.

- `templates/HOUSE-RULES.md`: the template that write mode fills in.
- `scripts/house_rules_lint.py`: checks a HOUSE-RULES.md for required sections, a
  "Last changed" date, leftover `[PLACEHOLDER]` text, length, approval owners, a valid
  checks block and existing source files. Reports check coverage.
- `scripts/house_rules_scan.py`: scans a folder against the checks block for money amounts
  outside the price source, banned words and secrets (masked).
- `references/*.md`: one file per mode, plus `principles.md`.

Run the scripts with Python 3.9 or newer. They use only the standard library, need no
network, and only read files:

```
python3 <skill-folder>/scripts/house_rules_lint.py HOUSE-RULES.md
python3 <skill-folder>/scripts/house_rules_scan.py HOUSE-RULES.md .
```

Both accept `--json` and `--help`. Exit codes: 0 = no findings, 1 = findings, 2 = error.
If Python is not available, say so and do the checks by reading the files, marking
anything you could not check.

## The rulebook format in one glance

- A short header: purpose in two sentences, `Last changed: YYYY-MM-DD by Name`.
- Required sections: Conflict order, One source per fact, Never publish, Approvals, Data
  and secrets, Stop and ask, Self-check, Checks, Changelog.
- Optional section: What does not belong here.
- Approvals is a table with a "Who approves" column; every row names a person or role.
- A rule ends with `` `auto: <check>` `` when a script checks it (`sources.<fact>`,
  `money_pattern`, `banned_words`, `secret_scan` or `external`), with `` `checkable` `` when
  a script could check it but none does yet, and with nothing when it needs judgment.
- The Checks section holds one fenced block with the language `house-rules-checks`
  containing JSON with these keys: `sources` (fact to list of files), `money_pattern`
  (true or false; money amounts are allowed only in the files under `sources.prices`),
  `banned_words`, `secret_scan` (true or false) and `ignore_paths`. Paths are relative to
  the HOUSE-RULES.md file.
- Placeholders are capital letters in square brackets, like `[OWNER]`, so the linter can
  find any that are left.

## How to hook the rulebook into an agent

Suggest one line, and add it only after a yes:

- In `CLAUDE.md`: `@HOUSE-RULES.md`
- In `AGENTS.md`: `Read HOUSE-RULES.md before every task and follow it. If it conflicts with this file, HOUSE-RULES.md wins.`

## What this skill is not

It is not a runtime security layer: a rulebook and a scanner do not stop an agent from
acting. It is no replacement for legal advice or for a human approving what matters.
Say this plainly if the user expects more.
