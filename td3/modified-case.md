# TD3 - Step 5: the modified case of the day

**The fact that changes** ([modified-case-en.md](modified-case-en.md)): the provider withdrew `openai/gpt-oss-120b`. Every call to this model is refused before any answer (HTTP 404, no value, no token counter). No other route serves this model. The prices and the other models do not change.

No network call: we start again from our traces. The same script builds both tables:

```bash
python3 td3/build_tables.py
```

How the fact is applied in `build_tables.py`:

- each call to `gpt-oss-120b` becomes one refused call: it stays in `attempts`, goes into `access_failures`, has no tokens and costs 0;
- the quorums keep n = 3 and k = 2: `gpt-oss-120b` stays in n and does not vote, so a question has an answer only when the two other members agree;
- the routing rule keeps its text. On F2, its first model is `gpt-oss-120b`. Our rule says that when it is unavailable, the next model is `qwen3.8-27b` (Groq free, 4/4 on F2 in TD1). We count the refused call and the call to Qwen. The paid route of `gpt-oss-120b` is withdrawn too.

## 1. The new table

[modified-case-table.csv](modified-case-table.csv), same columns as [configuration-table.csv](configuration-table.csv). The outcome of each question is in [modified-case-per-question.csv](modified-case-per-question.csv). The first table is kept as it is at the commit of 15:30.

| Configuration | Right / wrong / no answer (of 20) | Attempts | Access failures | Coverage | API equivalent (USD) | Per question (USD) |
|---|---|---:|---:|---:|---:|---:|
| 1. gpt-oss-20b alone | 18 / 2 / 0 | 20 | 0 | 20/20 | 0.00416198 | 0.00020810 |
| 2. gpt-oss-120b alone | 0 / 0 / 20 | 20 | 20 | 0/0 | 0.00000000 | 0.00000000 |
| 3. day model alone | 18 / 2 / 0 | 20 | 0 | 0/20 | N/A (subtotal 0) | N/A |
| 4. 2-of-3 quorum of TD2 | 10 / 0 / 10 | 63 | 24 | 19/39 | N/A (subtotal 0.01957520) | N/A |
| 5. 2-of-3 quorum of the day | 16 / 0 / 4 | 60 | 20 | 20/40 | N/A (subtotal 0.00416198) | N/A |
| 6. routing rule of TD2 | 20 / 0 / 0 | 24 | 4 | 20/20 | 0.00707050 | 0.00035352 |

## 2. The new decision

Same use case: a figure shown to a customer. Same costs: 200 USD per error, 2 USD per abstention (Lecture 3 example values).

| Configuration | Calls per question (USD) | Errors part (USD) | Abstentions part (USD) | Total per question (USD) |
|---|---|---|---|---|
| 1. gpt-oss-20b alone | 0.00020810 | 2/20 x 200 = 20.00 | 0/20 x 2 = 0 | **20.00020810** |
| 2. gpt-oss-120b alone | 0.00000000 | 0/20 x 200 = 0 | 20/20 x 2 = 2.00 | **2.00000000** |
| 3. day model alone | N/A (coverage 0/20) | 2/20 x 200 = 20.00 | 0/20 x 2 = 0 | **N/A** (errors + abstentions = 20.00) |
| 4. 2-of-3 quorum of TD2 | N/A (coverage 19/39, known part 0.01957520 / 20 = 0.00097876) | 0/20 x 200 = 0 | 10/20 x 2 = 1.00 | **N/A** (errors + abstentions = 1.00) |
| 5. 2-of-3 quorum of the day | N/A (coverage 20/40, known part 0.00416198 / 20 = 0.00020810) | 0/20 x 200 = 0 | 4/20 x 2 = 0.40 | **N/A** (errors + abstentions = 0.40) |
| 6. routing rule of TD2 | 0.00035352 | 0/20 x 200 = 0 | 0/20 x 2 = 0 | **0.00035352** |

**We still recommend line 4, the 2-of-3 quorum of TD2**, with the same check: no figure is shown unless 2 models agree (now Cohere and Qwen, since 120b no longer votes), and a person answers by hand when the vote abstains.

- Line 6 is still the cheapest (0.00035352 USD), but each question is answered by one model with no check, and its next model on F2 (Qwen) has no check either. This is not allowed for a customer figure.
- Line 5 has fewer abstentions (4 of 20 instead of 10 of 20), but no endpoint serves the day model today ([day-prices.csv](day-prices.csv), line 7). Same reason as in [decision.md](decision.md).
- Line 2 answers nothing: 20 of 20 questions go to a person (2.00 USD per question).

## 3. The difference explained

| Line | What changes | Why |
|---|---|---|
| 1. gpt-oss-20b alone | nothing | it never calls `gpt-oss-120b` |
| 2. gpt-oss-120b alone | access failures 0 → 20; known usage 20 → 0; coverage 20/20 → 0/0; tokens 12814 / 5272 → 0 / 0; API equivalent 0.00797174 → 0; real spend N/A → 0 (refused calls, HTTP 404); outcomes 20 / 0 / 0 → 0 / 0 / 20 | every call is refused before any answer |
| 3. day model alone | nothing | it never calls `gpt-oss-120b` |
| 4. 2-of-3 quorum of TD2 | access failures 4 → 24; known usage 59 → 39; costed 39 → 19; coverage 39/59 → 19/39; tokens 35947 / 10210 → 23133 / 4938; known subtotal 0.02754694 → 0.01957520; outcomes 17 / 0 / 3 → 10 / 0 / 10 | 120b no longer votes. 7 more questions have no answer (C01, C02, C08, C09, C11, C15, C16): on each, 120b was one of the 2 right votes and Cohere and Qwen do not return the same value |
| 5. 2-of-3 quorum of the day | access failures 0 → 20; known usage 60 → 40; costed 40 → 20; coverage 40/60 → 20/40; tokens 38586 / 13309 → 25772 / 8037; known subtotal 0.01213372 → 0.00416198; outcomes 20 / 0 / 0 → 16 / 0 / 4 | 120b no longer votes. No answer on C02 and C08 (20b wrong, day model right) and on C18 and C19 (day model wrong, 20b right) |
| 6. routing rule of TD2 | attempts 20 → 24; access failures 0 → 4; tokens 12814 / 5120 → 12746 / 4099; API equivalent 0.00496401 → 0.00707050; per question 0.00024820 → 0.00035352; outcomes unchanged 20 / 0 / 0 | on F2 (C02, C08, C09, C11), one refused call to 120b, then one call to Qwen, which is right on the 4 questions but has a higher price (0.80 / 4.00 instead of 0.33 / 0.71) |

The wrong answers do not change on any line: a withdrawn model gives no value, so it can only add questions with no answer.

**Does the recommendation change?** No: it is still line 4. But it now abstains on 10 of 20 questions instead of 3 of 20.

**What the withdrawal costs per question for our use case** (new total of line 4 less first total of line 4):

- Both totals are N/A because of the calls of `north-mini-code:free`. These are the same 20 calls with the same tokens in both tables, so this unknown part cancels in the difference.
- Abstentions: 1.00 - 0.30 = +0.70 USD
- Known calls: 0.00097876 - 0.00137735 = -0.00039859 USD (the 120b calls are no longer paid)
- **Difference: +0.69960141 USD per question**, almost all from the 7 more questions that a person must answer by hand.
