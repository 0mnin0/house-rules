# Write mode: a HOUSE-RULES.md in one interview

Goal: a filled-in copy of `templates/HOUSE-RULES.md` that passes `house_rules_lint.py`
with no findings, written only after the user has seen a summary and said yes.

## Before the interview

1. Check whether a HOUSE-RULES.md, CLAUDE.md, AGENTS.md or .cursorrules already exists.
   If one does, say so and ask whether to build on it or start fresh. Reuse answers it
   already contains instead of asking again.
2. Look at the project's files (top-level names only, no deep reading) so your questions can
   name real files, such as a price list or a reviews page.
3. Tell the user how it works in two sentences: about 15 short questions, one at a time,
   then a summary to confirm, then the file. They can say "skip" to any question.

## Interview rules

- **One question per message.** Wait for the answer before the next one.
- Follow the order of the template sections below.
- Offer a likely answer where you can ("Is data/prices.md the only place prices should
  come from?") so the user can reply with yes or a correction.
- Ask for names or roles, not just "the team". Every source and approval needs an owner.
- If an answer is vague ("be careful with prices"), ask one follow-up that turns it into a
  checkable rule ("Which file is right for prices?").
- If the user offers a repo overview, folder structure or tech stack, decline politely:
  "I'll leave that out. Agents can read it from the files, and extra context in a rulebook
  tends to cost more and help less. The rulebook keeps only decisions an agent cannot
  find out." Point to `principles.md` if they want the reasoning.
- Never fill a gap with a guess. If the user skips a question, leave that line out of the
  file instead of inventing an answer.

## Questions, in template order

Pick two to four per section. Skip what earlier answers already covered.

**Header**
1. What is the company or team called, and what does it do, in one sentence?
2. Who owns this rulebook and answers questions about it?

**Conflict order**
3. When two instructions disagree, what wins? Suggest: law and contracts, this file, a
   written instruction from the owner, other project files, the agent's judgment.
4. Is there anything that always beats speed, such as security, legal or a client contract?

**One source per fact**
5. Which facts do agents get wrong or must never guess? Suggest: prices, reviews, team
   names, product details, security or legal statements.
6. For each one: which single file is right, and who owns it?
7. Should money amounts be allowed only in the price file? (Turns on `money_pattern`.)

**Never publish**
8. Which words or phrases must never appear in anything you publish?
9. What content must never go out? Suggest: invented reviews or numbers, unreleased work,
   health or legal promises, customer data.

**Approvals**
10. Which actions need someone's yes first? Suggest: publishing, messages to customers or
    other outsiders, spending or refunding money, deleting, deploying.
11. For each action: who approves it, and how is the yes recorded (chat, email, ticket)?

**Data and secrets**
12. Where do keys and passwords live, and where must they never appear?
13. What personal data do agents see, and where must it stay?

**Stop and ask**
14. Besides the defaults (unclear rule, missing source, cannot be undone, money, outside
    contact, deleting), when should an agent stop and ask? Who do they ask?

**Self-check and Checks**
15. Are there folders the scanner should skip, such as exports, build output or vendor code?

## Summary before writing

Show the result as a short summary grouped by section, plus the full checks JSON. Then ask:
"Shall I write this to HOUSE-RULES.md?" Write nothing before the user says yes.

## Writing the file

1. Copy `templates/HOUSE-RULES.md` and fill it in. Remove every line the user skipped.
2. Set `Last changed:` to today's date (YYYY-MM-DD) and the owner's name, and add the first
   Changelog row.
3. Tag each rule: `` `auto: <check>` `` if the checks block covers it, `` `checkable` `` if a
   script could check it but none does yet, nothing if it needs judgment.
4. Make sure every file named in `sources` exists. If one does not, ask the user for the
   right path; do not create source files with made-up content.
5. Run `house_rules_lint.py` on the result. Fix any finding, or tell the user which ones are
   left and why.
6. Keep it under 150 lines. If it is longer, offer cuts.

## Hooking it in

Suggest the one line that loads the rulebook, and add it only after a yes:

- `CLAUDE.md`: add the line `@HOUSE-RULES.md`
- `AGENTS.md`: add `Read HOUSE-RULES.md before every task and follow it. If it conflicts with this file, HOUSE-RULES.md wins.`

Finish by offering enforce mode to add a CI check, or audit mode to check current work.
