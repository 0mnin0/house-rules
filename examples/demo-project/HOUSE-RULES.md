# House rules for AI agents at Tidewater Yoga

> Fictional example. Tidewater Yoga, its people and its prices are invented for this demo.

These are the business decisions an AI agent cannot work out from our files on its own.
Read this file before every task; if a rule here is unclear, stop and ask.

Last changed: 2026-12-17 by Lena Ortiz (owner). Read in under two minutes.

A rule marked `auto: <check>` is checked by a script, one marked as checkable could be
checked but is not yet, and unmarked rules need judgment.

## Conflict order

1. The law and signed contracts (studio lease, teacher contracts).
2. This file.
3. A written instruction from Lena for the current task.
4. Other project files (brand guide, CLAUDE.md).
5. Your own judgment.

If two teachers give you different instructions, stop and ask Lena.

## One source per fact

| Fact | The only valid source | Owner |
|---|---|---|
| Prices and class passes | data/prices.md | Lena |
| Student reviews and quotes | data/reviews.md | Lena |

- Money amounts appear only in data/prices.md. Pages link to the price page instead. `auto: sources.prices`
- Reviews are copied word for word from data/reviews.md, with the name as written there. `checkable`
- If a fact has no source, do not invent one: stop and ask.

## Never publish

- Banned words: guaranteed, cure, miracle, best in town. `auto: banned_words`
- Health promises. Yoga is exercise, not treatment.
- Invented numbers, reviews, ratings, student names or results.
- Photos of students without their written consent.

## Approvals

A missing answer is a no.

| Action | Who approves | How |
|---|---|---|
| Publish or change a page on the website | Lena | Written yes in the team chat |
| Send a newsletter or any message to students | Lena | Written yes in the team chat |
| Change a price or start a discount | Lena | Written yes in the team chat |
| Cancel or move a class | Sam Ruiz (studio manager) | Written yes in the team chat |
| Delete student data | Lena | Written yes by email |

## Data and secrets

- Never put keys, passwords or tokens into files, commits, chats or logs. `auto: secret_scan`
- Keys live in the hosting dashboard. Config files only name the variable.
- If you see a secret, show at most its first four characters and tell Lena.
- Student contact data stays in the booking system; never copy it into other files.

## Stop and ask

Stop and ask Lena before going on when:

- a rule in this file is unclear or two rules disagree,
- the source for a fact is missing or looks out of date,
- the next step cannot be undone,
- money is involved,
- a message would go to students or anyone outside the studio,
- something would be deleted.

## Self-check

Before you call a task done, confirm:

- [ ] Every price and review came from its source file.
- [ ] Nothing from "Never publish" is in the result.
- [ ] Every action from "Approvals" has a recorded yes.
- [ ] No secret appears anywhere in the result.
- [ ] You ran house_rules_scan.py, or said why you could not.

## Checks

```house-rules-checks
{
  "sources": {
    "prices": ["data/prices.md"],
    "reviews": ["data/reviews.md"]
  },
  "money_pattern": true,
  "banned_words": ["guaranteed", "cure", "miracle", "best in town"],
  "secret_scan": true,
  "ignore_paths": ["AUDIT-EXAMPLE.md"]
}
```

## What does not belong here

No site map, folder structure or description of the website builder. An agent can read
those from the files itself.

## Changelog

| Date | Change | Who |
|---|---|---|
| 2026-12-17 | First version | Lena Ortiz |
