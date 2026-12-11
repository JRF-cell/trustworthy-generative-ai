# Review of pair C (analysis) by pair B

**Reviewers (pair B):** _to fill: names of the members of pair B_
**Reviewed:** [analysis.md](analysis.md), commit "before review"

## What we recomputed

1. The tipping point between line 1 (`gpt-oss-20b` alone) and line 4 (2-of-3 quorum of TD2), the number that moves being X, the cost of the quorum calls per question:
   - line 1: 0.00020810 + 2/20 x 200 + 0/20 x 2 = 20.00020810
   - line 4: X + 0/20 x 200 + 3/20 x 2 = X + 0.30
   - X = 20.00020810 - 0.30 = **19.70020810 USD per question**, same as the analysis.
2. The Wilson interval of 0 wrong of 20 with the formula of the assignment (p = 0, n = 20, z = 1.96):
   - centre = (0 + 3.8416 / 40) / (1 + 3.8416 / 20) = 0.09604 / 1.19208 = 0.08057
   - half-width = 1.96 x sqrt(0 + 3.8416 / 1600) / 1.19208 = 1.96 x 0.04900 / 1.19208 = 0.08057
   - interval: 0 % to 16.1 %, same as the analysis and the table of the assignment.
3. The Wilson interval of 3 no answer of 20: 5.2 % to 36.0 %, same as the table of the assignment.
4. The cost of the errors at the upper bound: 0.161 x 200 = 32.20 USD per question, same as the analysis.

## What we found

- All the values are right.
- One sentence said "about 32.92 USD per question plus its calls". The value is exact (32.20 + 0.72 = 32.92), but the calls of the quorum are N/A, so the total at the upper bound is N/A. The word "about" was not precise.

## What was fixed

- The sentence in [analysis.md](analysis.md) now says: errors and abstentions at their upper bounds = 32.20 + 0.72 = 32.92 USD per question; with the calls (N/A), the total is N/A.
