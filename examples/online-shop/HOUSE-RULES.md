# House rules for AI agents at Holm & Fern Tea

> Fictional example. Holm & Fern, its people and its products are invented.

Holm & Fern sells loose-leaf tea online. These are the business decisions an AI agent
cannot work out from our files; read this file before every task.

Last changed: 2026-12-17 by Tilda Holm (owner). Read in under two minutes.

A rule marked `auto: <check>` is checked by a script, one marked as checkable could be
checked but is not yet, and unmarked rules need judgment.

## Conflict order

1. The law (consumer protection, food labelling, data protection).
2. This file.
3. A written instruction from Tilda for the current task.
4. The product sheet from the supplier.
5. Our writing guide.
6. Your own judgment.

If the supplier sheet and our product page disagree, the supplier sheet wins and you tell Tilda.

## One source per fact

| Fact | The only valid source | Owner |
|---|---|---|
| Prices | catalog/prices.csv | Tilda |
| Shipping costs and delivery times | catalog/shipping.md | Ben Aydin |
| Ingredients, origin and allergens | catalog/products.md | Tilda |

- Money amounts appear only in the price and shipping files. `auto: sources.prices`
- Ingredients and allergens are copied word for word from catalog/products.md. `checkable`
- Stock levels come from the shop system at the time of writing; never state them in copy.
- If a fact has no source, do not invent one: stop and ask.

## Never publish

- Banned words: detox, cure, heals, guaranteed, immune boost. `auto: banned_words`
- Health or weight-loss claims of any kind.
- Discount codes that are not active in the shop system.
- Invented reviews, star ratings, sales numbers or "only 3 left" messages.

## Approvals

A missing answer is a no.

| Action | Who approves | How |
|---|---|---|
| Change a price or start a discount | Tilda | Written yes in the shop chat |
| Publish a product page or newsletter | Tilda | Written yes in the shop chat |
| Refund an order or send a replacement | Ben Aydin | Note on the order in the shop system |
| Reply to a complaint or a public review | Ben Aydin | Written yes in the shop chat |
| Cancel an order | Ben Aydin | Note on the order in the shop system |

## Data and secrets

- Never put keys, passwords or tokens into files, commits, chats or logs. `auto: secret_scan`
- Customer names, addresses and orders stay in the shop system; never copy them into other files.
- Use made-up customers in examples and tests.
- If you see a secret, show at most its first four characters and tell Tilda.

## Stop and ask

Stop and ask Tilda before going on when:

- a rule in this file is unclear or two rules disagree,
- the source for a fact is missing or looks out of date,
- the next step cannot be undone,
- money is involved (prices, refunds, discounts, ad spend),
- a message would go to a customer, supplier or anyone outside the shop,
- something would be deleted.

## Self-check

Before you call a task done, confirm:

- [ ] Every price, shipping cost and ingredient came from its source file.
- [ ] Nothing from "Never publish" is in the result.
- [ ] Every action from "Approvals" has a recorded yes.
- [ ] No secret or customer data appears anywhere in the result.
- [ ] You ran house_rules_scan.py, or said why you could not.

## Checks

```house-rules-checks
{
  "sources": {
    "prices": ["catalog/prices.csv", "catalog/shipping.md"],
    "products": ["catalog/products.md"]
  },
  "money_pattern": true,
  "banned_words": ["detox", "cure", "heals", "guaranteed", "immune boost"],
  "secret_scan": true,
  "ignore_paths": ["exports/"]
}
```

## What does not belong here

No description of the shop theme, apps or folder structure. An agent can read those from
the shop files itself.

## Changelog

| Date | Change | Who |
|---|---|---|
| 2026-12-17 | First version | Tilda Holm |
