# TD3 - Step 3: the analysis

Figures from [configuration-table.csv](configuration-table.csv) (prices of 2026-12-02) and from [decision.md](decision.md). Use case: a figure shown to a customer, an error costs 200 USD and an abstention 2 USD.

## 1. The tipping point

**Configurations:** A is line 1, `gpt-oss-20b` alone. B is line 4, the 2-of-3 quorum of TD2 (our recommendation).

**Number that moves:** the cost of the calls of the quorum per question, written X. We cannot use the cost of an error here: the cost of the calls of B is N/A (the calls of `north-mini-code:free` have no paid price), so we look for the value of X that changes the decision. The cost of an error (200 USD) and of an abstention (2 USD) stay fixed.

From the table:

- A: calls 0.00020810 USD per question, 2 wrong of 20, 0 no answer of 20.
- B: calls X, 0 wrong of 20, 3 no answer of 20.

Equal total costs:

```
0.00020810 + 2/20 x 200 + 0/20 x 2 = X + 0/20 x 200 + 3/20 x 2
0.00020810 + 20 = X + 0.30
X = 19.70020810 USD per question
```

**Reading:** if the calls of the quorum cost less than 19.70 USD per question, the quorum is cheaper than `gpt-oss-20b` alone. Above, `gpt-oss-20b` alone is cheaper. Our use case is far below this point: the known part of the quorum calls is 0.00137735 USD per question (coverage 39/59). The 20 missing calls are the calls of `north-mini-code:free`. They would have to cost more than 19.70 USD per question to change the decision, so the recommendation holds even if their price is unknown.

## 2. The uncertainty

Our decision uses the wrong answers of line 4: **0 of 20**. With the Wilson interval (n = 20, z = 1.96, table of the assignment):

| Frequency used | Observed rate | 95 % interval |
|---|---|---|
| wrong answers of line 4: 0 of 20 | 0 % | 0 % to 16.1 % |
| no answer of line 4: 3 of 20 | 15 % | 5.2 % to 36.0 % |

**Decision at the upper bound.** If the real error rate of the quorum is 16.1 %, the cost of its errors is 0.161 x 200 = **32.20 USD per question**. With the abstentions at their upper bound too (0.360 x 2 = 0.72 USD), errors and abstentions cost 32.20 + 0.72 = 32.92 USD per question; with the calls (N/A), the total is N/A. The errors alone (32.20 USD) are already more than the 20.00020810 USD observed for `gpt-oss-20b` alone.

So 20 questions are not enough to prove that the quorum makes fewer errors than one model. Our recommendation still holds for two reasons:

- a figure shown to a customer needs a quorum or a deterministic check: a model alone with no check is not allowed, whatever its cost;
- `gpt-oss-20b` alone also has a wide interval: 2 wrong of 20 gives 2.8 % to 30.1 %, that is up to 0.301 x 200 = 60.20 USD per question.

Before production, more questions must be checked to make the interval narrower (Lecture 3: a sample of answers verified every week).

## 3. The limits

- The 20 questions are not independent (they come in families: period, age at a date, product list, combinations) and they are not drawn from real traffic.
- The reference values exist only on this test bench (`td1/reference-td1.csv`). In production, a new question has no reference.
- The 20 lines of the day model are replayed (run of 2026-09-25). They are not a consumption of the day, and no endpoint serves this model today.
- Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.
- One attempt per model and per question (plus the retries of Qwen after HTTP 429): we did not measure if a model gives the same answer twice.
- The API-equivalent cost is computed from token prices only: no context cache, no tool, no volume discount. Lines 3, 4 and 5 are N/A because some models have no paid price.
- The real spend of the Groq calls is N/A: we have no dated proof of the free plan in the repository.
- The cost of an error (200 USD) and of an abstention (2 USD) are example values of Lecture 3, not amounts given by a business.
