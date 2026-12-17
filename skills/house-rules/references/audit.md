# Audit mode: check work against HOUSE-RULES.md

Goal: a findings table the user can act on, where every finding points to a file and line
and says whether it is verified or suspected. Audit mode reports; it fixes nothing unless
the user says yes.

## Steps

1. **Find the rulebook.** Look for HOUSE-RULES.md in the project root. If there is none, say
   so and offer write mode. If the user named a different file, use that.
2. **Agree on the scope.** Which folder or files? Default: the folder that holds the
   rulebook. Say what you will skip (build output, vendor code, `ignore_paths`).
3. **Lint the rulebook first.**
   `python3 <skill-folder>/scripts/house_rules_lint.py HOUSE-RULES.md`
   If it reports errors in the checks block, tell the user; the scan depends on it.
4. **Run the scanner.**
   `python3 <skill-folder>/scripts/house_rules_scan.py HOUSE-RULES.md <path>`
   Every line it prints is a verified finding: file, line, rule and match are exact.
   Secrets in its output are already masked; keep them masked.
5. **Do the checks no script can do.** Read the files in scope with the rulebook open and
   look for, at least:
   - quotes, reviews or ratings that are not word for word in the reviews source,
   - numbers, results or claims that come from no source,
   - promises the "Never publish" section forbids, even without a banned word,
   - process or how-to texts that tell someone (or an agent) to take an action from the
     Approvals table without getting the yes first,
   - facts that contradict their source file (a price on a page that differs from the
     price file is both a money finding and a wrong fact),
   - personal data or customer details outside the place the rulebook allows.
6. **Mark each finding.** `verified` when a file and line prove it, for example a quote that
   is not in the reviews file. `suspected` when it depends on something you cannot see,
   for example whether an approval was given in a chat.
7. **Write the report** in the format below. Do not edit any file.
8. **Offer fixes.** List the fixes you would make and ask which ones to apply. Apply only
   those, then run the scanner again and report the new count.

## Severity

- **critical**: a secret, personal data or legally risky content is exposed or about to be.
- **high**: wrong or invented facts that reach customers, such as prices, reviews or
  promises; an action that skips a required approval.
- **medium**: a rule is broken but nothing has reached anyone outside yet.
- **low**: style, a banned word in an internal draft, a missing tag.

## Report format

Start with one line on what was checked (rulebook, folder, date, scanner version or
commit if known). Then the table:

| ID | Severity | Rule (section) | Location | Finding | Suggestion | Status |
|---|---|---|---|---|---|---|
| A1 | critical | Data and secrets | config/site.env:6 | API key in a config file: `sk-t********` | Remove it, rotate the key, reference an environment variable | verified |

- Number findings A1, A2, and so on, sorted by severity.
- "Rule (section)" names the section of HOUSE-RULES.md that the finding breaks.
- "Location" is `file:line`. For a finding that spans a file, use the first relevant line.
- Never quote a secret beyond its first four characters.

End with:

- `N findings in M files` (count every row of the table, and the files they are in),
- which checks were automatic (scanner) and which were done by reading,
- anything you could not check and why,
- the fix list, with the question which fixes to apply.
