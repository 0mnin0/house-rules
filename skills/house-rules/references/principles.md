# Principles

Load this file when you need to explain why the rulebook looks the way it does, or when a
user wants to add something that does not belong in it.

## The design principle

A rulebook for AI agents contains only what an agent cannot find out by itself. That means
business decisions:

- which source is right for a fact (prices, reviews, team bios, security statements),
- what is never published,
- what needs whose approval before it happens,
- which instruction wins when two disagree,
- when to stop and ask.

It does not contain a repo overview, a folder structure, a list of frameworks or a
description of the tech stack. An agent can read those from the files. Every rule that can
be checked automatically gets a check, so the rulebook does not depend on the agent
remembering it.

## Where this comes from

Gloaguen et al. studied context files such as AGENTS.md for coding agents:

> Gloaguen et al., "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for
> Coding Agents?", ICLR 2026. arXiv:2602.11988. https://arxiv.org/abs/2602.11988

The authors, from ETH Zurich, report that such context files do not generally improve how
often coding agents solve tasks, while raising inference cost by more than 20 percent on
average. The agents followed the instructions well, but repository overviews did not help.
The authors see context files as useful for non-standard practices an agent could not
infer, and advise testing any such file before relying on it. Figures as of arXiv version 3
(29 September 2026).

How to read this honestly:

- The study looked at coding tasks in software repositories. It did not test business
  rulebooks, websites, shops or the kind of work this skill audits.
- We take a design principle from it: keep the file short and limited to what the agent
  cannot discover. That is a reasonable inference, not a result.
- The study is not evidence that this skill works. Nothing here has been measured that way.
  Do not tell users otherwise.

## Rules for good rules

Use these when writing or reviewing a rulebook.

1. **Checkable.** A rule says what a correct result looks like, so a person or a script can
   tell whether it was followed. "Prices only from data/prices.md" is checkable. "Be careful
   with prices" is not.
2. **Unambiguous.** One reading only. Name the file, the person, the word. Avoid "usually",
   "where possible", "appropriate", "high quality".
3. **Owned.** Every source and every approval names a person or role who answers questions
   about it and keeps it current.
4. **No duplicates.** Each rule appears once. If CLAUDE.md and HOUSE-RULES.md both state it,
   keep it in HOUSE-RULES.md and link to it from the other file.
5. **A conflict order.** The file says which instruction wins when two disagree, and that
   the agent stops and asks when it cannot tell.
6. **Short.** Under about 150 lines, readable in under two minutes. If a rule never changes
   what the agent does, delete it.
7. **Discoverable facts stay out.** If the agent could learn it by reading the files, it does
   not belong in the rulebook.
8. **Checked where possible.** If a script can check a rule, add the check and tag the rule
   `` `auto: <check>` ``. Rules that stay text are tagged `` `checkable` `` or left for
   judgment, so everyone can see which is which.
