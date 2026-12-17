# House rules for AI agents at Ledgerline

> Fictional example. Ledgerline, its people and its plans are invented.

Ledgerline is a small invoicing app for freelancers. These are the business decisions an
AI agent cannot work out from our code or docs; read this file before every task.

Last changed: 2026-12-17 by Ines Kowalski (CEO). Read in under two minutes.

A rule marked `auto: <check>` is checked by a script, one marked as checkable could be
checked but is not yet, and unmarked rules need judgment.

## Conflict order

1. The law and our signed data processing agreements.
2. This file.
3. Our security policy (trust/security-facts.md).
4. A written instruction from the engineering lead or Ines for the current task.
5. Docs, tickets, CLAUDE.md and AGENTS.md.
6. Your own judgment.

Security beats speed: if a task and the security policy disagree, stop and ask.

## One source per fact

| Fact | The only valid source | Owner |
|---|---|---|
| Plan names, prices and limits | pricing/plans.md | Ines |
| Security, hosting and uptime statements | trust/security-facts.md | Tomasz Berg |

- Money amounts appear only in pricing/plans.md; the app reads prices from billing settings. `auto: sources.prices`
- Security and uptime statements are copied word for word from trust/security-facts.md. `checkable`
- Release dates and roadmap items are never stated outside the team.
- If a fact has no source, do not invent one: stop and ask.

## Never publish

- Banned words: guaranteed, unhackable, bank-grade, military-grade. `auto: banned_words`
- Customer names, logos or numbers without a signed reference agreement.
- Uptime, speed or savings figures that are not in a source file.
- Statements about tax or legal compliance beyond what trust/security-facts.md says.

## Approvals

A missing answer is a no.

| Action | Who approves | How |
|---|---|---|
| Merge to the main branch | Engineering lead | Approved pull request review |
| Run a migration or script on production data | Tomasz Berg | Approved change ticket |
| Send an email to users | Ines | Written yes in the team chat |
| Change a plan, price or limit | Ines | Written yes in the team chat |
| Publish release notes or a blog post | Ines | Written yes in the team chat |

## Data and secrets

- Never put keys, passwords or tokens into code, commits, tickets, chats or logs. `auto: secret_scan`
- Never copy production customer data into tests, prompts or tickets; use fixtures.
- Secrets live in the secret manager and reach the app as environment variables.
- If you see a secret, show at most its first four characters and tell Tomasz.

## Stop and ask

Stop and ask the engineering lead before going on when:

- a rule in this file is unclear or two rules disagree,
- the source for a fact is missing or looks out of date,
- the next step cannot be undone (migrations, deletes, force pushes),
- money is involved (billing, refunds, plan changes),
- a message would go to users or anyone outside Ledgerline,
- a task touches authentication, permissions or invoices already sent.

## Self-check

Before you call a task done, confirm:

- [ ] Every price and security statement came from its source file.
- [ ] Nothing from "Never publish" is in the result.
- [ ] Every action from "Approvals" has a recorded yes.
- [ ] No secret or customer data appears in code, tests or logs.
- [ ] You ran house_rules_scan.py and the test suite, or said why you could not.

## Checks

```house-rules-checks
{
  "sources": {
    "prices": ["pricing/plans.md"],
    "security": ["trust/security-facts.md"]
  },
  "money_pattern": true,
  "banned_words": ["guaranteed", "unhackable", "bank-grade", "military-grade"],
  "secret_scan": true,
  "ignore_paths": ["node_modules/", "dist/", "coverage/"]
}
```

## What does not belong here

No architecture overview, folder structure, framework list or build commands. An agent
can read those from the code itself.

## Changelog

| Date | Change | Who |
|---|---|---|
| 2026-12-17 | First version | Ines Kowalski |
