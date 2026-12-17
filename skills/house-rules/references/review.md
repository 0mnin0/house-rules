# Review mode: rate and shorten an existing rule file

Goal: a fair score for an existing CLAUDE.md, AGENTS.md, .cursorrules, HOUSE-RULES.md or
similar file, concrete cuts, and on request a shorter version as a proposal. Review mode
never overwrites the original.

## Steps

1. Read the whole file. Note its line count.
2. If it is a HOUSE-RULES.md, also run `house_rules_lint.py` on it and use the findings.
3. Score it on the rubric below, citing line numbers for every point you take off.
4. List concrete cuts and rewrites.
5. Ask whether the user wants a revised version. If yes, show it in the chat or write it to
   a new file such as `HOUSE-RULES.proposed.md`, only after a yes. Do not replace the
   original.

## Rubric

Score each criterion 0, 1 or 2. Maximum 16.

| Criterion | 2 | 1 | 0 |
|---|---|---|---|
| Length | under 150 lines | 150 to 300 lines | over 300 lines |
| Contradictions | none | one, minor | rules that cannot both be followed |
| Duplicates | none | a few repeated rules | the same rule in several places or files |
| Vague wording | rules name files, people, words | some "where possible", "appropriate" | mostly vague |
| Unchecked rules | checkable rules have checks or tags | some do | none do |
| Repo overview share | none | under a fifth of the file | a fifth or more is overview, folder tree or stack |
| Conflict order | stated | implied | missing |
| Owners | every source and approval has an owner | some do | none do |

How to judge:

- **Contradictions**: two rules that cannot both be followed in the same task, such as
  "always ask before publishing" and "publish fixes directly".
- **Duplicates**: also count rules repeated across CLAUDE.md, AGENTS.md and HOUSE-RULES.md
  if the user shares them.
- **Vague wording**: words like "carefully", "appropriate", "high quality", "usually",
  "where possible" without a measurable meaning.
- **Repo overview share**: count lines that describe folders, files, frameworks, commands or
  architecture an agent could read from the project itself. Build and test commands the
  agent cannot guess may stay, but belong in CLAUDE.md or AGENTS.md, not the rulebook.
- **Unchecked rules**: see `enforce.md` for the three groups.

## Output

```
Score: N / 16

| Criterion | Score | Evidence (lines) |
|---|---|---|

Cuts:
- Lines 12-40: folder tree. Remove; the agent can read the folders.
- Line 55: "be careful with prices". Replace with "Prices only from data/prices.md."

Missing:
- No conflict order. Suggest: law and contracts, this file, written instruction, other files.
```

Close with the line count before and after the proposed cuts, and offer to write the
revised version or to start write mode with the useful parts as answers.
