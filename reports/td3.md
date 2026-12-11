# TD3 Report - Quantifying and Deciding

**Course:** Trustworthy Generative AI - ESILV  
**Date:** December 11, 2026  
**Class:** DIA 5  
**Subgroup:** 2  
**Members:** FERHAT Jawed, PONS-BOUREGBA Roman, MAITREHENRY Hugo, SIMON Alvina, HENNOUCHE Yanice, HAMOURI Badis, IMGHI Fatima

## 1. Objective

TD3 puts a cost on each way of answering the 20 questions (one model, a quorum, our routing rule), on the data of the day, and chooses the configuration that a named use case justifies. Then one fact changes (a model is withdrawn) and we make the table and the decision again.

## 2. Environment and data

- Statement: TD3, final version online (pack `2026-12-11-students-7`).
- Data of the day, copied as received in `td3/`: [day-prices.csv](../td3/day-prices.csv) (prices of 2026-12-02, two updated), [traces-day-model.csv](../td3/traces-day-model.csv) and its `.jsonl` copy (20 **replayed** lines of `inclusionai/ling-3.0-flash-sante:free`, run of 2026-09-25), [modified-case-en.md](../td3/modified-case-en.md).
- Our data: the 103 real TD1 traces ([traces-td1.csv](../td1/traces-td1.csv)), the references ([reference-td1.csv](../td1/reference-td1.csv)), `vote_k_sur_n` and the routing rule of TD2.
- No new network call was made in TD3.

Command, from the root of the repository: `python3 td3/build_tables.py`. See [td3/README.md](../td3/README.md).

## 3. Work completed

| Step | Result | File |
|---|---|---|
| 1. Configuration table | 6 lines, two cost columns, coverage, outcomes | [configuration-table.csv](../td3/configuration-table.csv) |
| 2. Outcomes and decision | figure shown to a customer, 200 USD per error, 2 USD per abstention; recommendation: 2-of-3 quorum of TD2 | [decision.md](../td3/decision.md) |
| 3. Analysis | tipping point 19.70 USD per question, interval 0 % to 16.1 %, limits | [analysis.md](../td3/analysis.md) |
| Slides | three slides | [slides.md](../td3/slides.md), [slides.pdf](../td3/slides.pdf) |
| Cross-review | one file per pair | [review-A.md](../td3/review-A.md), [review-B.md](../td3/review-B.md), [review-C.md](../td3/review-C.md) |
| 5. Modified case | `gpt-oss-120b` withdrawn: new table, same recommendation, +0.69960141 USD per question | [modified-case.md](../td3/modified-case.md), [modified-case-table.csv](../td3/modified-case-table.csv) |
| 6. Figures and evidence | one line per figure of slide 3 | [slide3-sources.md](../td3/slide3-sources.md) |

## 4. Main results

On the data of the day (observations on 20 questions):

| Configuration | Right / wrong / no answer (of 20) | API equivalent per question (USD) |
|---|---|---|
| 1. gpt-oss-20b alone | 18 / 2 / 0 | 0.00020810 |
| 2. gpt-oss-120b alone | 20 / 0 / 0 | 0.00039859 |
| 3. day model alone (replay) | 18 / 2 / 0 | N/A (no paid route) |
| 4. 2-of-3 quorum of TD2 | 17 / 0 / 3 | N/A (coverage 39/59) |
| 5. 2-of-3 quorum of the day | 20 / 0 / 0 | N/A (coverage 40/60) |
| 6. routing rule of TD2 | 20 / 0 / 0 | 0.00024820 |

- The new prices of 2026-12-02 are higher than the prices of 2026-10-05: 0.33 / 0.71 instead of 0.15 / 0.60 for `gpt-oss-120b`, 0.17 / 0.36 instead of 0.075 / 0.30 for `gpt-oss-20b`.
- The day model is wrong on C18 and C19 (age questions in the combinations family). Its errors are never on the same questions as the errors of `gpt-oss-20b`, so the quorum of the day is right on 20 of 20.
- We recommend the quorum of TD2 for a figure shown to a customer, because a model alone has no check and no endpoint serves the day model today.

## 5. Successes and failures

- Success: the table is rebuilt by one command from the traces, and the routing line uses the code of the TD2 rule, so the written rule and the code give the same model on each question.
- Success: every cost of slide 3 goes back to the token counters and to a dated price line.
- Failure / limit: the real spend of the Groq calls stays N/A. `cost_native` is empty and we have no dated proof of the Groq free plan in the repository.
- Failure / limit: three of the six lines have a total cost N/A, because Cohere and the day model have no paid route of the exact same model.

## 6. Causes and hypotheses

- Most wrong answers are on the age of the customer (families F2, F2b and combinations): wrong birth-date window, off-by-one on the boundaries, reversed age arithmetic. Hypothesis: the models do not handle "exactly 25 years old on a date" in SQLite without a clear example.
- The withdrawal of `gpt-oss-120b` adds no wrong answer but 7 questions with no answer to the quorum of TD2: on these questions, Cohere and Qwen do not return the same value.

## 7. Limitations

- The 20 questions are not independent and are not drawn from real traffic.
- The reference values exist only on this test bench.
- The 20 lines of the day model are replayed; they are not a consumption of the day.
- 20 questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum (0 wrong of 20 still allows up to 16.1 %).
- The costs of an error and of an abstention are example values of Lecture 3, not amounts given by a business.

## 8. Team Contributions

| Pair | Step | Members | Checked in the cross-review |
|---|---|---|---|
| Pair A | Step 1: costs and configuration table; Step 5: new table | FERHAT Jawed, PONS-BOUREGBA Roman, HENNOUCHE Yanice | the decision of pair B: outcomes of line 4, total cost of line 1, errors and abstentions of line 4 ([review-B.md](../td3/review-B.md)) |
| Pair B | Step 2: outcomes and decision; Step 5: new decision | MAITREHENRY Hugo, SIMON Alvina | the analysis of pair C: tipping point, Wilson intervals, cost at the upper bound ([review-C.md](../td3/review-C.md)) |
| Pair C | Step 3: tipping point, interval, limits; Step 6: figures and evidence | HAMOURI Badis, IMGHI Fatima | the cost of line 6 of pair A, recomputed by hand from the traces ([review-A.md](../td3/review-A.md)) |

## 9. Next Steps

- Add a dated proof of the Groq free plan, so that the real spend of the Groq calls can be written.
- Check more questions per family (a sample every week) to make the 95 % interval narrower.
- Find a paid route of the exact same model for Cohere, or replace it in the panel, so that the quorum has a complete cost.

## 10. Prompts and AI Assistance

No model was called in TD3 and the prompts did not change since TD1 (`prompt_sha256` in `td1/traces-td1.csv`). AI assistance was used to help write the script and the text. All values come from the traces and the files of the day, and are rebuilt by `python3 td3/build_tables.py`. The group is responsible for checking the results.
