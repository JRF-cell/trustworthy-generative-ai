# Review of pair A (configuration table) by pair C

**Reviewers (pair C):** _to fill: names of the members of pair C_
**Reviewed:** [configuration-table.csv](configuration-table.csv), commit "before review"

## What we recomputed

Line 6 (routing rule of TD2), recomputed by hand from [td1/traces-td1.csv](../td1/traces-td1.csv) and [day-prices.csv](day-prices.csv), without `build_tables.py`:

- The rule calls `gpt-oss-120b` on F2 (C02, C08, C09, C11) and `gpt-oss-20b` on the 16 other questions (`td2/C-routing/atelier-routage.py`, `choose`).
- `gpt-oss-20b`, 16 calls: 10286 input tokens, 3583 output tokens.
  (10286 x 0.17 + 3583 x 0.36) / 1,000,000 = 0.00303850 USD
- `gpt-oss-120b`, 4 calls (C02: 632 / 325, C08: 632 / 317, C09: 632 / 477, C11: 632 / 418): 2528 input tokens, 1537 output tokens.
  (2528 x 0.33 + 1537 x 0.71) / 1,000,000 = 0.00192551 USD
- Total: 0.00303850 + 0.00192551 = **0.00496401 USD**, per question 0.00496401 / 20 = **0.00024820 USD**.

## What we found

- The total and the cost per question of line 6 are the same as in the table (0.00496401 and 0.00024820).
- 20 attempts, coverage 20/20, 20 + 0 + 0 = 20: correct.
- Line 3 (day model): `known_subtotal_usd_ex_tax` is 0.00000000 with `costed_attempts` = 0. This 0 is a sum over 0 calls, not a measured cost of 0, but the line did not say it. A reader could take it for a cost.

## What was fixed

- `build_tables.py` now writes in the `limitations` of a line with no costed call: "no call can be costed: the known subtotal 0 is a sum over 0 calls, not a cost of 0". Table rebuilt.
