# House rules for AI agents at Fieldnote Studio

> Fictional example. Fieldnote Studio, its people and its clients are invented.

Fieldnote is a six-person design and web agency. These are the business decisions an
AI agent cannot work out from our files; read this file before every task.

Last changed: 2026-12-17 by Jonas Weber (managing partner). Read in under two minutes.

A rule marked `auto: <check>` is checked by a script, one marked as checkable could be
checked but is not yet, and unmarked rules need judgment.

## Conflict order

1. The law, signed client contracts and NDAs.
2. This file.
3. The client brief for the current project, as confirmed in writing.
4. A written instruction from the project lead.
5. Our brand and writing guide.
6. Your own judgment.

If the client brief and the project lead disagree, stop and ask Jonas.

## One source per fact

| Fact | The only valid source | Owner |
|---|---|---|
| Day rates and package prices | facts/rates.md | Jonas |
| Clients we may name publicly | facts/references.md | Jonas |
| Team names, roles and bios | facts/team.md | Mira Okafor |

- Money amounts appear only in facts/rates.md. Proposals link to it or quote it word for word. `auto: sources.prices`
- A client is named in public only if facts/references.md lists them. `checkable`
- Team bios are copied from facts/team.md; never add awards or past employers.
- If a fact has no source, do not invent one: stop and ask.

## Never publish

- Banned words: guaranteed, world-class, pixel-perfect, award-winning. `auto: banned_words`
- Work under NDA, or client work before the client has launched it.
- Results we did not measure ourselves ("doubled their sales").
- Invented quotes, reviews, ratings or client logos.

## Approvals

A missing answer is a no.

| Action | Who approves | How |
|---|---|---|
| Send a proposal or estimate to a client | Jonas | Comment "approved" on the draft |
| Send any other message to a client | Project lead | Written yes in the project channel |
| Publish a case study | Jonas, plus the client in writing | Signed release on file |
| Agree to a deadline or extra scope | Project lead | Written yes in the project channel |
| Buy fonts, stock photos or plugins | Mira Okafor | Written yes in the team chat |

## Data and secrets

- Never put keys, passwords or tokens into files, commits, chats or logs. `auto: secret_scan`
- Client logins live in the team password manager; ask for access, never copy them out.
- Client files stay in the client's project folder; never reuse them for another client.
- If you see a secret, show at most its first four characters and tell Jonas.

## Stop and ask

Stop and ask the project lead before going on when:

- a rule in this file is unclear or two rules disagree,
- the source for a fact is missing or looks out of date,
- the next step cannot be undone (deploys, DNS changes, deleting files),
- money or scope is involved,
- a message would go to a client or anyone outside Fieldnote,
- you are unsure whether work is under NDA.

## Self-check

Before you call a task done, confirm:

- [ ] Every price, client name and bio came from its source file.
- [ ] Nothing from "Never publish" is in the result.
- [ ] Every action from "Approvals" has a recorded yes.
- [ ] No secret or client login appears anywhere in the result.
- [ ] You ran house_rules_scan.py, or said why you could not.

## Checks

```house-rules-checks
{
  "sources": {
    "prices": ["facts/rates.md"],
    "references": ["facts/references.md"],
    "team": ["facts/team.md"]
  },
  "money_pattern": true,
  "banned_words": ["guaranteed", "world-class", "pixel-perfect", "award-winning"],
  "secret_scan": true,
  "ignore_paths": ["node_modules/", "dist/"]
}
```

## What does not belong here

No folder structure, tool list or description of our tech stack. An agent can read those
from the project files itself.

## Changelog

| Date | Change | Who |
|---|---|---|
| 2026-12-17 | First version | Jonas Weber |
