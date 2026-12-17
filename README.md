# house-rules

House rules for your AI agents. Written in one interview, checked against your real work.

`house-rules` is an Agent Skill that writes a short rulebook (HOUSE-RULES.md) for the AI agents in your company, checks work against it, and shows which rules are only text.

## Why

Agent instruction files tend to grow into long overviews of the project. A study from ETH Zurich ([Gloaguen et al., "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?", ICLR 2026, arXiv:2602.11988](https://arxiv.org/abs/2602.11988)) found that context files such as AGENTS.md do not generally improve how often coding agents solve tasks, while raising inference cost by more than 20 percent on average. The agents followed the files well, but the repository overviews that are often recommended did not help. The authors see such files as useful for practices an agent could not otherwise know. The study looked at coding tasks, not at business rulebooks; we take a design principle from it, not proof that this skill works: a rulebook holds only what an agent cannot find out by itself, and every rule that can be checked gets a check.

So a HOUSE-RULES.md contains business decisions (which source is right for a fact, what is never published, what needs whose approval, which rule wins in a conflict) and leaves out repo overviews, folder trees and tech stacks. More in [principles.md](skills/house-rules/references/principles.md).

## What the skill does

| Mode | What it does | Example prompt |
|---|---|---|
| write | Interviews you, one question at a time, and writes HOUSE-RULES.md | "Write house rules for the agents in this project." |
| audit | Checks pages, copy, configs and processes against the rulebook, with file and line | "Audit the website folder against our house rules." |
| enforce | Sorts every rule into "checked automatically", "checkable, no check yet" or "judgment only", and adds checks | "Which of our house rules are actually checked? Add a CI check." |
| review | Scores an existing CLAUDE.md, AGENTS.md or .cursorrules and proposes cuts | "Review our AGENTS.md and shorten it." |

In every mode the skill changes no file without your yes, never prints a secret in full, and marks each finding as verified (proven by a file and line) or suspected.

## Installation

With the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add 0mnin0/house-rules
```

Manually: copy the folder `skills/house-rules` to `~/.claude/skills/` (all your projects) or to `.claude/skills/` in one project. Other agents that read Agent Skills use their own skills folder.

Then load the rulebook in every session, with one line:

- `CLAUDE.md`: `@HOUSE-RULES.md`
- `AGENTS.md`: `Read HOUSE-RULES.md before every task and follow it. If it conflicts with this file, HOUSE-RULES.md wins.`

Write mode offers to add this line for you.

## Quickstart

1. Ask your agent: "Write house rules for this project." Answer about 15 short questions, check the summary, say yes.
2. Ask: "Audit this project against HOUSE-RULES.md." You get a findings table; nothing is changed until you pick fixes.
3. Ask: "Which of our rules are checked automatically? Add a CI check." Copy the proposed workflow into your repository.

## Example audit

Excerpt from [examples/demo-project/AUDIT-EXAMPLE.md](examples/demo-project/AUDIT-EXAMPLE.md), a real run on a small fictional yoga studio site with planted violations:

```
$ python3 house_rules_scan.py HOUSE-RULES.md .
config/site.env:6:secret_scan:API key (sk- format): sk-t******** (35 chars, masked)
config/site.env:7:secret_scan:PASSWORD with a value: demo******** (24 chars, masked)
(one line about a banned word omitted here)
site/faq.md:7:money_pattern:money amount '99 EUR' outside the price source
site/home.md:8:money_pattern:money amount '€12' outside the price source
5 findings in 4 files (7 files scanned).
```

| ID | Severity | Rule (section) | Location | Finding | Status |
|---|---|---|---|---|---|
| A3 | high | One source per fact; Never publish | site/home.md:15 | Review by "Daniel M." is not in data/reviews.md, and it makes a health promise. | verified |
| A6 | high | Approvals | process/newsletter.md:9 | "Send the newsletter to all subscribers" with no step for getting a yes. | verified |
| A8 | low | One source per fact | site/faq.md:7 | "valid for six months" has no source file. | suspected |

The audit ends with "9 findings in 5 files": five from the scanner, four found by reading. The invented review and the missing approval step are rules no script can check, which is the point of enforce mode: it shows which rules depend on someone reading carefully.

## Scripts and CI

Both scripts are in `skills/house-rules/scripts/`. They need Python 3.9 or newer and nothing else, make no network calls and only read files. Exit codes: 0 = no findings, 1 = findings, 2 = error. Add `--json` for machine-readable output.

```bash
python3 house_rules_lint.py HOUSE-RULES.md
python3 house_rules_scan.py HOUSE-RULES.md path/to/project
```

- `house_rules_lint.py` checks the rulebook: required sections, a "Last changed" date, leftover `[PLACEHOLDER]` text, length (warning over 150 lines), an owner for every approval, a valid checks block with existing source files. It also reports "X of Y checkable rules have an automatic check."
- `house_rules_scan.py` reads the `house-rules-checks` block in HOUSE-RULES.md and finds money amounts outside the price source, banned words (whole word, any case) and common secret patterns (private keys, common API key formats, `password=` with a value). Secrets are always masked. It skips `ignore_paths`, `.git`, binary files and files over 1 MB.

The checks live in the rulebook itself, in one fenced block:

````markdown
```house-rules-checks
{
  "sources": { "prices": ["data/prices.md"], "reviews": ["data/reviews.md"] },
  "money_pattern": true,
  "banned_words": ["best in town"],
  "secret_scan": true,
  "ignore_paths": ["exports/"]
}
```
````

To run both checks on every pull request in your own repository, copy [.github/workflows/house-rules-check.example.yml](.github/workflows/house-rules-check.example.yml) to `.github/workflows/house-rules-check.yml` and set the path to your rulebook.

The template is in [skills/house-rules/templates/HOUSE-RULES.md](skills/house-rules/templates/HOUSE-RULES.md). Filled-in examples for a fictional [agency](examples/agency/HOUSE-RULES.md), [online shop](examples/online-shop/HOUSE-RULES.md) and [SaaS startup](examples/saas/HOUSE-RULES.md) are in `examples/`.

## What this is not

- Not a runtime security layer. A rulebook and a scanner do not stop an agent from acting; they make rules clear and catch some breaks after the fact.
- Not a replacement for legal advice.
- Not a replacement for a human approving what matters.

## License

[MIT](LICENSE)

---

Built by Armin Mujic, OMNINO (https://omnino.cc). Use it, change it, share it.
