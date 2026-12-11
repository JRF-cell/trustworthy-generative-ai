# TD3 - Step 2: the outcomes and the decision

All the figures come from [configuration-table.csv](configuration-table.csv) and [per-question-outcomes.csv](per-question-outcomes.csv), built by `python3 td3/build_tables.py` from the root of the repository. Each frequency is an observation on this batch of 20 questions.

## 1. The outcomes

The day model is added to our trace table in [traces-td3.csv](traces-td3.csv). For a quorum we run `vote_k_sur_n` (`td1/skeleton-multi-llm-en.py`) on the last attempt of each member. The vote does not read the reference: we compare with `td1/reference-td1.csv` after the vote.

| Configuration | Right | Wrong | No answer | Which questions |
|---|---|---|---|---|
| 1. gpt-oss-20b alone | 18 of 20 | 2 of 20 | 0 of 20 | wrong on C02 (0) and C08 (25920) |
| 2. gpt-oss-120b alone | 20 of 20 | 0 of 20 | 0 of 20 | |
| 3. day model alone | 18 of 20 | 2 of 20 | 0 of 20 | wrong on C18 (25290) and C19 (0) |
| 4. 2-of-3 quorum of TD2 | 17 of 20 | 0 of 20 | 3 of 20 | no answer on C10, C17, C19 |
| 5. 2-of-3 quorum of the day | 20 of 20 | 0 of 20 | 0 of 20 | |
| 6. routing rule of TD2 | 20 of 20 | 0 of 20 | 0 of 20 | |

Line 5: on C02 and C08, `gpt-oss-20b` is wrong but 120b and the day model agree on the right value. On C18 and C19 the day model is wrong but 120b and 20b agree. The two wrong models are never wrong on the same question, so the vote always finds 2 right votes.

## 2. The use case and its costs

**Use case: a revenue figure shown to a customer** (for example in the customer's monthly report).

| | Value | Where it comes from |
|---|---|---|
| Cost of an error | 200 USD | a wrong figure gives a complaint, a refund or a customer who doubts the figures. Example value of Lecture 3 (cm3-en.html, slide "Three use cases, three error costs"). No business gave us its own amount. |
| Cost of an abstention | 2 USD | a person answers by hand. Example value of the same slide. |

## 3. Total cost per question

```
total cost per question = cost of the calls per question + (wrong / 20) x 200 + (no answer / 20) x 2
```

| Configuration | Calls per question (USD) | Errors part (USD) | Abstentions part (USD) | Total per question (USD) |
|---|---|---|---|---|
| 1. gpt-oss-20b alone | 0.00020810 | 2/20 x 200 = 20.00 | 0/20 x 2 = 0 | **20.00020810** |
| 2. gpt-oss-120b alone | 0.00039859 | 0/20 x 200 = 0 | 0/20 x 2 = 0 | **0.00039859** |
| 3. day model alone | N/A (coverage 0/20: no call can be costed) | 2/20 x 200 = 20.00 | 0/20 x 2 = 0 | **N/A** (errors + abstentions = 20.00) |
| 4. 2-of-3 quorum of TD2 | N/A (coverage 39/59, known part 0.02754694 / 20 = 0.00137735) | 0/20 x 200 = 0 | 3/20 x 2 = 0.30 | **N/A** (errors + abstentions = 0.30) |
| 5. 2-of-3 quorum of the day | N/A (coverage 40/60, known part 0.01213372 / 20 = 0.00060669) | 0/20 x 200 = 0 | 0/20 x 2 = 0 | **N/A** (errors + abstentions = 0) |
| 6. routing rule of TD2 | 0.00024820 | 0/20 x 200 = 0 | 0/20 x 2 = 0 | **0.00024820** |

Lines 4 and 5 are N/A because `cohere/north-mini-code:free` and the day model have no dated paid price of the exact same model ([day-prices.csv](day-prices.csv), lines 5 and 7).

## 4. The recommendation

**We recommend line 4, the 2-of-3 quorum of TD2** (`gpt-oss-120b`, `north-mini-code:free`, `qwen3.8-27b`, k = 2).

**Check:** no figure is shown to the customer unless 2 models of the panel return the same value. When the vote abstains, a person answers by hand (2 USD).

Why not the other lines:

- **Lines 2 and 6** have the lowest totals (0.00039859 and 0.00024820 USD), but each question is answered by one model with no check. For a figure shown to a customer, the assignment asks for a quorum or a deterministic check. A model alone is acceptable only for a low-stakes use.
- **Line 1** costs 20.00020810 USD per question because of its 2 wrong answers of 20 (C02, C08).
- **Line 5** gives the best figures of the two quorums: 0 abstentions instead of 3 of 20, so 0.30 USD per question less than line 4 on this batch. But it uses the day model, and [day-prices.csv](day-prices.csv) line 7 says "none: no endpoint serves this model" (OpenRouter, 2026-12-02). Its 20 lines are replays of a run of 2026-09-25. We cannot call this model today, so line 5 cannot be deployed. Line 4 is the only quorum of our table whose three models we called ourselves (`nature = real`).

The price of this choice on our batch: 0.30 USD per question of abstentions (3 of 20 x 2 USD), plus the calls of the quorum, whose cost is N/A (known part 0.00137735 USD per question).

## 5. Limits of the decision

- 0 wrong answers of 20 does not mean an error rate of zero: see the interval in [analysis.md](analysis.md).
- The total of line 4 is N/A: the 20 calls of `north-mini-code:free` have no paid price. The tipping point in [analysis.md](analysis.md) shows how much they would have to cost to change the decision.
- C08 shows that two models can agree on a wrong value (TD2, [reports/td2.md](../reports/td2.md), section 4). The quorum protects us only when the members do not make the same mistake.
