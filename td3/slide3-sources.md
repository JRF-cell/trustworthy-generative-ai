# TD3 - Step 6: each figure of slide 3 linked to its evidence

Slide 3 is in [slides.md](slides.md). All paths start from the root of the repository. The tables are rebuilt with `python3 td3/build_tables.py`. In `td3/configuration-table.csv`, line 1 is the header and lines 2 to 7 are the configurations 1 to 6. In `td3/per-question-outcomes.csv`, line 2 is C01 and line 21 is C20.

| Figure on slide 3 | Value | Evidence | Inputs |
|---|---|---|---|
| Cost of an error | 200 USD | Lecture 3 (cm3-en.html), slide "Three use cases, three error costs", line "Figure shown to a customer"; written in `td3/decision.md`, section 2 | example value of the lecture |
| Cost of an abstention | 2 USD | same slide, same line; `td3/decision.md`, section 2 | example value of the lecture |
| Recommended configuration | line 4, 2-of-3 quorum of TD2 | `td3/decision.md`, section 4; panel in `td3/configuration-table.csv`, line 5, column `panel` | |
| API equivalent | N/A | `td3/configuration-table.csv`, line 5, column `api_equivalent_usd_ex_tax` | the 20 calls of `cohere/north-mini-code:free` have no paid price: `td3/day-prices.csv`, line 5 |
| Coverage | 39/59 | `td3/configuration-table.csv`, line 5, columns `costed_attempts` (39) and `known_usage_attempts` (59) | 63 attempts less 4 calls refused with HTTP 429 (Qwen, C17, C18, C19 x2 in `td1/traces-td1.csv`) = 59 answered calls; 20 (120b) + 19 (Qwen) can be costed |
| Known part of the calls | 0.00137735 USD per question | `td3/configuration-table.csv`, line 5, column `known_subtotal_usd_ex_tax` = 0.02754694; `python3 -c "print(round(0.02754694/20, 8))"` | `gpt-oss-120b`: the 20 rows `groq:openai/gpt-oss-120b:C01` to `:C20` of `td1/traces-td1.csv`, 12814 input and 5272 output tokens, price `td3/day-prices.csv` line 2 (0.33 / 0.71, 2026-12-02) = 0.00797174. `qwen3.8-27b`: the 19 rows `groq:qwen/qwen3.8-27b:*` with `http_status` 200, 11939 input and 2506 output tokens, price `td3/day-prices.csv` line 4 (0.80 / 4.00, 2026-12-02) = 0.01957520. Command: `python3 -c "print(round((12814*0.33+5272*0.71)/1e6, 8), round((11939*0.80+2506*4.00)/1e6, 8))"` |
| Real spend | N/A | `td3/configuration-table.csv`, line 5, columns `actual_spend_usd_ex_tax` and `actual_spend_evidence` | `cost_native` is empty on the Groq rows of `td1/traces-td1.csv` |
| Right / wrong / no answer | 17 / 0 / 3 of 20 | `td3/configuration-table.csv`, line 5, columns `correct`, `incorrect`, `abstentions` | `td3/per-question-outcomes.csv`, column "4. 2-of-3 quorum of TD2": no answer on C10 (line 11), C17 (line 18), C19 (line 20) |
| Errors + abstentions | 0.30 USD per question | `td3/decision.md`, section 3, line 4 of the table | 0/20 x 200 + 3/20 x 2 |
| Total per question | N/A | `td3/decision.md`, section 3 | the cost of the calls is N/A |
| gpt-oss-20b alone | 20.00020810 USD per question, 2 wrong of 20 | `td3/configuration-table.csv`, line 2 (0.00020810 per question, 2 incorrect); `td3/decision.md`, section 3 | wrong on C02 (line 3) and C08 (line 9) of `td3/per-question-outcomes.csv`; 0.00020810 + 2/20 x 200 |
| gpt-oss-120b alone | 0.00039859 USD per question | `td3/configuration-table.csv`, line 3, column `api_equivalent_per_question_usd_ex_tax` | 0.00797174 / 20 |
| Routing rule | 0.00024820 USD per question | `td3/configuration-table.csv`, line 7, column `api_equivalent_per_question_usd_ex_tax` | recomputed by hand in `td3/review-A.md` |
| Quorum of the day: 0.30 less on abstentions | 0.30 USD per question | `td3/configuration-table.csv`, line 6 (0 abstentions) against line 5 (3 abstentions) | 3/20 x 2 = 0.30 |
| Quorum of the day: no endpoint | "none: no endpoint serves this model" | `td3/day-prices.csv`, line 7, column `paid_route` | source: OpenRouter endpoints page of the model, 2026-12-02 |
| Tipping point | 19.70 USD per question | `td3/analysis.md`, section 1; `python3 -c "print(round(0.00020810 + 2/20*200 - 3/20*2, 8))"` prints 19.7002081 | line 1: 0.00020810, 2 wrong of 20; line 4: 0 wrong, 3 no answer of 20 |
| 95 % interval | 0 % to 16.1 % | `td3/analysis.md`, section 2; `python3 -c "from math import sqrt; p,n,z=0/20,20,1.96; c=(p+z*z/(2*n))/(1+z*z/n); h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); print(round(max(0,c-h),3), round(c+h,3))"` prints 0 0.161 | 0 wrong of 20 for line 4 |
| Errors at the upper bound | 32.20 USD per question | `td3/analysis.md`, section 2; `python3 -c "print(round(0.161*200, 2))"` prints 32.2 | 16.1 % x 200 USD |

**Check of three links** (to be done by a member of another pair before the commit): follow the paths of "Coverage", "Known part of the calls" and "Tipping point", and check that the value shown is found.
