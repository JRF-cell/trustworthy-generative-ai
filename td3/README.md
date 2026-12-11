# TD3 - Quantifying and deciding

We reuse the TD1 and TD2 traces. No new model call was made.

## Files

| File | Content |
|---|---|
| [day-prices.csv](day-prices.csv) | data of the day, as received: dated prices of the paid routes (two updated on 2026-12-02) |
| [traces-day-model.csv](traces-day-model.csv), [traces-day-model.jsonl](traces-day-model.jsonl) | data of the day, as received: 20 replayed trace lines of `inclusionai/ling-3.0-flash-sante:free` |
| [modified-case-en.md](modified-case-en.md) | modified case of the day, as received |
| [build_tables.py](build_tables.py) | the file that computes both tables |
| [traces-td3.csv](traces-td3.csv) | our TD1 trace table with the 20 lines of the day model added (written by `build_tables.py`) |
| [configuration-table.csv](configuration-table.csv) | Step 1: the configuration table on the data of the day |
| [modified-case-table.csv](modified-case-table.csv) | Step 5: the same six lines with `openai/gpt-oss-120b` withdrawn |
| [per-question-outcomes.csv](per-question-outcomes.csv), [modified-case-per-question.csv](modified-case-per-question.csv) | the outcome of each configuration on each question (written by `build_tables.py`) |
| [decision.md](decision.md) | Step 2: outcomes, use case, total cost per question, recommendation |
| [analysis.md](analysis.md) | Step 3: tipping point, 95 % interval, limits |
| [slides.md](slides.md), [slides.pdf](slides.pdf) | the three slides (text and PDF) |
| [review-A.md](review-A.md), [review-B.md](review-B.md), [review-C.md](review-C.md) | cross-review of the work of each pair |
| [modified-case.md](modified-case.md) | Step 5: new table, new decision, difference explained |
| [slide3-sources.md](slide3-sources.md) | Step 6: each figure of slide 3 linked to its evidence |

## Command

From the root of the repository:

```bash
python3 td3/build_tables.py
```

It reads `td1/traces-td1.csv`, `td1/reference-td1.csv`, `td3/traces-day-model.csv`, `td3/day-prices.csv`, the vote `vote_k_sur_n` of `td1/skeleton-multi-llm-en.py` and the routing rule of `td2/C-routing/atelier-routage.py`. It writes the three CSV files above.

## How the table is computed

- One call: (input tokens x input price + output tokens x output price) / 1,000,000, prices in USD per million tokens. The output tokens are `tokens_completion` only: on the Groq routes, the reasoning tokens are already inside it.
- `attempts` counts every call, retries included (Qwen: 23 calls on 20 questions, 4 of them refused with HTTP 429).
- A call refused with an HTTP status (429, 404) is in `attempts` and `access_failures`, costs 0 and has no tokens.
- `coverage` = `costed_attempts` / `known_usage_attempts`. When one answered call has no dated price of the exact same model, the total is N/A and `known_subtotal_usd_ex_tax` gives the sum of the calls that we can cost.
- Real spend is a separate column. Groq gives no `cost_native` and the repository has no dated proof of the Groq free plan, so the Groq lines stay N/A. OpenRouter gives `cost_native` = 0.
- The day model lines are replayed (run of 2026-09-25): their counters are those of that run, not a consumption of the day.
- Outcomes: one model alone is right when its value equals `td1/reference-td1.csv`, wrong for another value, and gives no answer when it returns no value. A quorum uses `vote_k_sur_n`: no consensus is a question with no answer. The cost per question is divided by the 20 questions asked.
- `elapsed_seconds` is the sum of the latencies of the calls (`latency_ms`).
- Line 6 is the routing rule of TD2, dashboard use: the code `choose` of `td2/C-routing/atelier-routage.py` gives the model of each question (`gpt-oss-120b` on F2: C02, C08, C09, C11; `gpt-oss-20b` on the 16 other questions).

## One call computed by hand

Question C01, model `openai/gpt-oss-20b`, trace line `groq:openai/gpt-oss-20b:C01` in [td1/traces-td1.csv](../td1/traces-td1.csv) (data row 21, file line 118):

- input tokens: 638 (`tokens_prompt`)
- output tokens: 144 (`tokens_completion`; the 56 `tokens_reasoning` are already inside, not added)
- prices of the day, Groq Developer, 2026-12-02 ([day-prices.csv](day-prices.csv), line 3): 0.17 USD input, 0.36 USD output per million tokens

(638 x 0.17 + 144 x 0.36) / 1,000,000 = (108.46 + 51.84) / 1,000,000 = **0.0001603 USD excl. tax**

## Results

Data of the day ([configuration-table.csv](configuration-table.csv)):

| Configuration | Right / wrong / no answer (of 20) | Attempts | Access failures | Coverage | API equivalent (USD) | Per question (USD) | Real spend (USD) |
|---|---|---:|---:|---:|---:|---:|---:|
| 1. gpt-oss-20b alone | 18 / 2 / 0 | 20 | 0 | 20/20 | 0.00416198 | 0.00020810 | N/A |
| 2. gpt-oss-120b alone | 20 / 0 / 0 | 20 | 0 | 20/20 | 0.00797174 | 0.00039859 | N/A |
| 3. day model alone | 18 / 2 / 0 | 20 | 0 | 0/20 | N/A (subtotal 0) | N/A | 0 (replay) |
| 4. 2-of-3 quorum of TD2 | 17 / 0 / 3 | 63 | 4 | 39/59 | N/A (subtotal 0.02754694) | N/A | N/A |
| 5. 2-of-3 quorum of the day | 20 / 0 / 0 | 60 | 0 | 40/60 | N/A (subtotal 0.01213372) | N/A | N/A |
| 6. routing rule of TD2 | 20 / 0 / 0 | 20 | 0 | 20/20 | 0.00496401 | 0.00024820 | N/A |

These are observations on this batch of 20 questions: no general error rate, no permanent ranking of the models.
