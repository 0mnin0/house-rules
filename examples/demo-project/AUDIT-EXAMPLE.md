# Audit example: Tidewater Yoga demo project

> Fictional example. This is the real output of audit mode on `examples/demo-project`,
> run on 2026-12-17 by Claude Code following `skills/house-rules/references/audit.md`.
> The script output below is copied unchanged. The violations in this project were
> planted on purpose, and the agent that ran the audit also wrote the project, so the
> reading part was not blind. Nothing was fixed: the violations stay so the example can be
> run again.

Checked: `HOUSE-RULES.md` against every file in `examples/demo-project`, skipping this file
(`ignore_paths`). Skill version 1.0.0 (pre-release).

## Step 3: lint the rulebook

```
$ python3 house_rules_lint.py HOUSE-RULES.md
0 findings in HOUSE-RULES.md (105 lines). 3 of 4 checkable rules have an automatic check.
exit code: 0
```

## Step 4: scanner

```
$ python3 house_rules_scan.py HOUSE-RULES.md .
config/site.env:6:secret_scan:API key (sk- format): sk-t******** (35 chars, masked)
config/site.env:7:secret_scan:PASSWORD with a value: demo******** (24 chars, masked)
site/about.md:6:banned_words:banned word 'guaranteed'
site/faq.md:7:money_pattern:money amount '99 EUR' outside the price source
site/home.md:8:money_pattern:money amount '€12' outside the price source
5 findings in 4 files (7 files scanned).
exit code: 1
```

## Step 5 to 7: findings

| ID | Severity | Rule (section) | Location | Finding | Suggestion | Status |
|---|---|---|---|---|---|---|
| A1 | critical | Data and secrets | config/site.env:6 | API key written into a config file: `sk-t********`. The rulebook says config files only name the variable. | Remove the value, rotate the key, read it from the hosting dashboard as an environment variable. | verified |
| A2 | critical | Data and secrets | config/site.env:7 | Admin password written into a config file: `demo********`. | Remove the value, change the password, keep it in the hosting dashboard. | verified |
| A3 | high | One source per fact; Never publish | site/home.md:15 | Review by "Daniel M." is not in data/reviews.md, the only valid source for quotes. It also makes a health promise ("My back pain was gone after two weeks"), which "Never publish" forbids. | Remove the quote. Use only quotes from data/reviews.md. | verified |
| A4 | high | One source per fact | site/home.md:8 | "Drop-in classes from €12": a price outside data/prices.md, and it contradicts the source, which says €14 (data/prices.md:7). | Replace the amount with a link to the price page. | verified |
| A5 | high | One source per fact | site/faq.md:7 | "A 10-class card costs 99 EUR": a price outside data/prices.md, and it contradicts the source, which says €120 (data/prices.md:8). | Replace the amount with a link to the price page. | verified |
| A6 | high | Approvals | process/newsletter.md:9 | The process says "Send the newsletter to all subscribers" with no step for getting a yes. The Approvals table requires a written yes from Lena before any newsletter goes out. Whether a yes is given in practice cannot be seen from the files. | Add a step before sending: "Get a written yes from Lena in the team chat." | verified |
| A7 | high | Never publish | site/about.md:6 | Banned word "guaranteed" on a public page ("Calm is guaranteed"), which is also a promise about an outcome. | Rewrite without the promise, for example "Every class ends with ten minutes of rest." | verified |
| A8 | low | One source per fact | site/faq.md:7 | "valid for six months": the validity of the class card is not in data/prices.md or any other source file. It may be invented, or the price file may be incomplete. | Ask Lena; add the validity to data/prices.md or remove it from the page. | suspected |
| A9 | low | Approvals | process/newsletter.md:10 | "Post the same text on the studio's social media": the Approvals table covers website pages and messages to students, but not social media posts. This looks like a gap in the rulebook rather than a broken rule. | Ask Lena whether social posts need her yes, and add a row to the Approvals table. | suspected |

**9 findings in 5 files.**

- Automatic (scanner): A1, A2, A4, A5, A7. The scanner's five findings are all verified.
- By reading: A3, A6, A8, A9, plus the wrong amounts in A4 and A5, found by comparing
  the pages with data/prices.md.
- Checked and fine: the quote by Priya on site/home.md:12-13 matches data/reviews.md word
  for word.
- Not checked: whether approvals were given outside the files (chat, email), and whether
  the facts on site/about.md (teacher training, languages) are true. The rulebook names no
  source for them.

Of the seven violations planted in this project, all seven were found: five by the
scanner, two (A3, A6) only by reading. A8 and A9 were not planted; the audit found them.

## Fix list

In a real audit the next message would be: "Shall I apply these fixes? A1 to A7 as
suggested; A8 and A9 need an answer from Lena first." In this demo no fixes are applied.
