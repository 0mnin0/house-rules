# House rules for AI agents at [COMPANY]

These are the business decisions an AI agent cannot work out from our files on its own.
Read this file before every task; if a rule here is unclear, stop and ask.

Last changed: [DATE] by [NAME]. Read in under two minutes.

A rule marked `auto: <check>` is checked by a script, one marked as checkable could be
checked but is not yet, and unmarked rules need judgment.

## Conflict order

When two instructions disagree, the higher one wins:

1. The law and signed contracts.
2. This file.
3. A written instruction from [OWNER] for the current task.
4. Other project files (style guides, briefs, CLAUDE.md, AGENTS.md).
5. Your own judgment.

If the conflict is between two people at the same level, stop and ask [OWNER].

## One source per fact

Each fact has exactly one file that is right. Copy facts from there; never type them from memory.

| Fact | The only valid source | Owner |
|---|---|---|
| Prices | [PRICE FILE] | [OWNER] |
| Customer reviews and quotes | [REVIEWS FILE] | [OWNER] |
| [FACT] | [FILE] | [OWNER] |

- Money amounts appear only in the price source. `auto: sources.prices`
- Quotes and reviews are copied word for word from the reviews source. `checkable`
- If a fact has no source, do not invent one: stop and ask.

## Never publish

- Banned words: [WORDS]. `auto: banned_words`
- Invented numbers, reviews, ratings, customer names or results.
- Promises about outcomes we cannot control.
- [ITEM]

## Approvals

These actions need a yes from the named person before they happen. A missing answer is a no.

| Action | Who approves | How |
|---|---|---|
| Publish anything public (site, shop, social post) | [OWNER] | [CHANNEL] |
| Send a message to a customer or any outside person | [OWNER] | [CHANNEL] |
| Spend or refund money | [OWNER] | [CHANNEL] |
| Delete data, files or accounts | [OWNER] | [CHANNEL] |

## Data and secrets

- Never paste keys, passwords or tokens into files, commits, chats or logs. `auto: secret_scan`
- If you see a secret, show at most its first four characters and tell [OWNER].
- Personal data of customers stays in [SYSTEM]; do not copy it into other files.
- [ITEM]

## Stop and ask

Stop and ask [OWNER] before going on when:

- a rule in this file is unclear or two rules disagree,
- the source for a fact is missing or looks out of date,
- the next step cannot be undone,
- money is involved,
- a message would go to someone outside the company,
- something would be deleted.

## Self-check

Before you call a task done, confirm:

- [ ] Every fact came from its source in "One source per fact".
- [ ] Nothing from "Never publish" is in the result.
- [ ] Every action from "Approvals" has a recorded yes.
- [ ] No secret appears anywhere in the result.
- [ ] You ran the checks below, or said why you could not.

## Checks

Machine-readable settings for `house_rules_scan.py`. Paths are relative to this file.

```house-rules-checks
{
  "sources": {
    "prices": ["[PRICE FILE]"],
    "reviews": ["[REVIEWS FILE]"]
  },
  "money_pattern": true,
  "banned_words": ["[WORD]"],
  "secret_scan": true,
  "ignore_paths": [".git/", "node_modules/"]
}
```

## What does not belong here

No repo overview, folder structure or tech stack description: an agent can read those from
the files itself, and unneeded context tends to cost more and help less.
See `references/principles.md` in the house-rules skill.

## Changelog

| Date | Change | Who |
|---|---|---|
| [DATE] | First version | [NAME] |
