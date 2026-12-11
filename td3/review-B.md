# Review of pair B (outcomes and decision) by pair A

**Reviewers (pair A):** FERHAT Jawed, PONS-BOUREGBA Roman, HENNOUCHE Yanice  
**Reviewed:** [decision.md](decision.md), commit "before review"

## What we recomputed

1. The outcomes of line 4 (2-of-3 quorum of TD2), counted by hand from the values of the three members in [per-question-outcomes.csv](per-question-outcomes.csv) and [td2/A-quorum/vote-comparison-td2.csv](../td2/A-quorum/vote-comparison-td2.csv):
   - C10: 558980 (120b), invalid SQL (Cohere), 119410 (Qwen): 1 vote max, no answer.
   - C17: 258180, 371990, 248490: 1 vote max, no answer.
   - C19: 1990 (120b), 0 (Cohere), HTTP 429 twice (Qwen): 1 vote max, no answer.
   - The 17 other questions: 2 or 3 votes on the reference value.
   - So 17 right, 0 wrong, 3 no answer, as in the decision. Same result as TD2.
2. The total cost per question of line 1 (`gpt-oss-20b` alone) for a figure shown to a customer:
   0.00020810 + 2/20 x 200 + 0/20 x 2 = 0.00020810 + 20 + 0 = **20.00020810 USD**, same as the decision.
3. The errors and abstentions part of line 4: 0/20 x 200 + 3/20 x 2 = **0.30 USD**, same as the decision.

## What we found

- The figures of the decision are the same as ours.
- The recommendation (line 4) is not the line with the lowest total (line 6, 0.00024820 USD). The difference is argued: one model with no check is not allowed for a customer figure, and line 5 uses a model that no endpoint serves today. We agree.
- The table of total costs had 5 lines out of 6: line 3 (day model alone) was missing. The assignment asks for 3 lines at least, but line 3 also has 2 wrong answers of 20 and should be shown.

## What was fixed

- Line 3 added to the table of total costs in [decision.md](decision.md): calls N/A (coverage 0/20), errors 2/20 x 200 = 20.00, abstentions 0, total N/A.
