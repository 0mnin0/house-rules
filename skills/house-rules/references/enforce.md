# Enforce mode: which rules are only text?

Goal: every rule in HOUSE-RULES.md is sorted into one of three groups, the user sees how
many checkable rules actually have a check, and missing checks are added after a yes.

## 1. Classify every rule

Read each rule (list items and table rows) in HOUSE-RULES.md and put it in one group:

- **checked automatically**: a script checks it today. In the file it ends with
  `` `auto: <check>` ``, and that check is switched on in the checks block. A rule tagged
  `auto:` whose check is missing or switched off belongs in the next group, and the linter
  reports it.
- **checkable, no check yet**: a script could decide it from the files alone, but nothing
  does. Examples: "quotes only from data/reviews.md", "no customer emails in the repo",
  "every page links to the privacy page".
- **judgment only**: needs a person or the agent to weigh it. Examples: "no promises we
  cannot keep", "tone is friendly". Do not pretend these can be automated.

Run the linter to get the current count:
`python3 <skill-folder>/scripts/house_rules_lint.py HOUSE-RULES.md`
Its last line reads "X of Y checkable rules have an automatic check." It counts the tags in
the file, so first make sure the tags match your classification.

Show the user a table:

| Rule | Section | Group | How it is or could be checked |
|---|---|---|---|

## 2. Propose checks for the middle group

For each "checkable, no check yet" rule, propose the smallest check that would catch a
break. Prefer, in this order:

1. **The checks block.** Many rules fit an existing key:
   - a fact with one valid file: add it to `sources`; for money, list the file under
     `sources.prices` and switch on `money_pattern`,
   - forbidden words or phrases: add them to `banned_words`,
   - keys and passwords: switch on `secret_scan`,
   - folders that are not your work (exports, vendor code): add them to `ignore_paths`.
2. **A CI step** that runs the linter and scanner on every pull request. Base it on
   `.github/workflows/house-rules-check.example.yml` from the house-rules repository.
3. **An existing tool** the project already uses (a spell checker with a word list, a link
   checker, a secret scanner). Tag those rules `` `auto: external` `` and name the tool in
   the rule.
4. **A pre-commit hook** (optional), for teams that want the scan before every commit.

Do not write new scripts for one-off rules unless the user asks. A rule that would need a
complex custom script usually stays "checkable, no check yet", and that is fine as long as
it is visible.

## 3. Apply after a yes

Show the exact changes first: the new checks JSON, the changed tags, the CI file, the hook.
Ask "Shall I make these changes?" and change nothing before the user says yes. Then:

1. Update the `house-rules-checks` block and the tags in HOUSE-RULES.md, and add a
   Changelog row with today's date.
2. Run the linter. It must report no findings.
3. Run the scanner on the project. New checks often find existing breaks: report them as an
   audit (see `audit.md`) instead of fixing them silently.

### CI step

Copy `house-rules-check.example.yml` to `.github/workflows/house-rules-check.yml` in the
user's repository and adjust the path to HOUSE-RULES.md and the folder to scan. For other
CI systems, the two commands are all that is needed:

```
python3 house-rules/skills/house-rules/scripts/house_rules_lint.py HOUSE-RULES.md
python3 house-rules/skills/house-rules/scripts/house_rules_scan.py HOUSE-RULES.md .
```

Both exit with 1 when they find something, which fails the build.

### Pre-commit hook (optional)

Save as `.git/hooks/pre-commit` and make it executable (`chmod +x`). Adjust the path to the
scripts.

```sh
#!/bin/sh
SCRIPTS=".claude/skills/house-rules/scripts"
python3 "$SCRIPTS/house_rules_lint.py" HOUSE-RULES.md || exit 1
python3 "$SCRIPTS/house_rules_scan.py" HOUSE-RULES.md . || exit 1
```

## Output

End with the line from the linter, after any changes:

"X of Y checkable rules have an automatic check."

Then list the rules that stay "checkable, no check yet" and the "judgment only" rules, so
the user knows which rules depend on people reading carefully.
