# TD3 - Three slides (subgroup 2, DIA 5)

---

## Slide 1 - The models compared

Last attempt of each model on each question. "ok" = equal to the reference, a bold number = wrong value, other text = no value.
Sources: [td3/traces-td3.csv](traces-td3.csv) (TD1 traces + day model), [td1/reference-td1.csv](../td1/reference-td1.csv).

| Case | 20b | 120b | qwen | cohere | dots | day model |
|---|---|---|---|---|---|---|
| C01 | ok | ok | sql_rejected | ok | ok | ok |
| C02 | **0** | ok | ok | sql_invalid | **0** | ok |
| C03-C07 | ok | ok | ok | ok | ok | ok |
| C08 | **25920** | ok | ok | **0** | **25920** | ok |
| C09 | ok | ok | ok | **0** | **0** | ok |
| C10 | ok | ok | **119410** | sql_invalid | **0** | ok |
| C11 | ok | ok | ok | **0** | **0** | ok |
| C12-C14 | ok | ok | ok | ok | ok | ok |
| C15 | ok | ok | **0** | ok | **138920** | ok |
| C16 | ok | ok | **367050** | ok | **1367540** | ok |
| C17 | ok | ok | **248490** | **371990** | ok | ok |
| C18 | ok | ok | ok | ok | **39580** | **25290** |
| C19 | ok | ok | HTTP 429 x2 | **0** | ok | **0** |
| C20 | ok | ok | ok | ok | ok | ok |
| **Right** | **18 of 20** | **20 of 20** | **14 of 20** | **13 of 20** | **12 of 20** | **18 of 20** |

**Causes of the failures:**
- Most errors are on the age of the customer (F2, F2b, combinations): wrong birth-date window (one day instead of one year: C08), off-by-one on the boundaries (Qwen C16, C17), reversed age arithmetic (Cohere C08, C11).
- Day model: C18 keeps only the orders placed on the customer's birthday; C19 keeps only the customers born exactly on 2001-09-25.
- No value: invalid SQL (Cohere C02, C10), Markdown block refused by the validator (Qwen C01), quota HTTP 429 (Qwen C19).

**Dated price of each paid route** (USD per million tokens, input / output, [td3/day-prices.csv](day-prices.csv)):
gpt-oss-120b 0.33 / 0.71 and gpt-oss-20b 0.17 / 0.36 (Groq Developer, 2026-12-02, updated); qwen3.8-27b 0.80 / 4.00 (Groq Developer, 2026-12-02, unchanged); north-mini-code, dots-3-note, day model: N/A, no paid route of the exact same model.

---

## Slide 2 - The quorum and the wrong consensus

Decisions of the 2-of-3 vote ([td3/per-question-outcomes.csv](per-question-outcomes.csv)):

| | Without the day model (line 4: 120b, cohere, qwen) | With the day model (line 5: 120b, 20b, day model) |
|---|---|---|
| Right | 17 of 20 | 20 of 20 |
| Wrong | 0 of 20 | 0 of 20 |
| No answer (abstention) | 3 of 20: C10, C17, C19 | 0 of 20 |

- Line 4 abstains on C10 and C17 (the 3 models give 3 different values or an error) and on C19 (Qwen refused twice with HTTP 429, Cohere gives 0).
- Line 5 never abstains: 20b is wrong on C02 and C08, the day model on C18 and C19, never on the same question.
- An abstention is not a detected error: the vote only says that k = 2 votes were not reached.

**Wrong consensus (real, TD1 traces of 2026-10-21): C08.** `gpt-oss-20b` and `dots-3-note` both return **25920** cents; the reference is **605580**. Both queries keep only the customers born on 2001-09-24 (one day) instead of all the customers aged 25 (one year). A 2-of-3 panel 20b + dots + cohere would accept 25920.

**What would have detected it:** the exact reference query (age computed with the month-day comparison), or a check of the birth-date window that the SQL really tests: one day instead of one year. Details: [reports/td2.md](../reports/td2.md), section 4.

---

## Slide 3 - The recommended configuration

**Use case:** a revenue figure shown to a customer. **Cost of an error: 200 USD. Cost of an abstention: 2 USD** (example values, Lecture 3).

**Recommended:** line 4, the 2-of-3 quorum of TD2 (gpt-oss-120b, north-mini-code:free, qwen3.8-27b, k = 2).
**Check:** no figure is shown unless 2 models agree; when the vote abstains, a person answers by hand.

| Cost per question (USD excl. tax) | Value |
|---|---|
| API equivalent | N/A (coverage 39/59; known part 0.00137735) |
| Real spend | N/A (Groq: no `cost_native` and no dated proof of the free plan) |
| Outcomes | 17 right, 0 wrong, 3 no answer, of 20 |
| Errors + abstentions | 0/20 x 200 + 3/20 x 2 = 0.30 |
| Total | N/A |

**Compared with:** gpt-oss-20b alone 20.00020810 USD per question (2 wrong of 20); gpt-oss-120b alone 0.00039859 and routing rule 0.00024820, but one model with no check; quorum of the day 0.30 less on abstentions, but no endpoint serves the day model today.

**Tipping point:** the quorum stays cheaper than gpt-oss-20b alone while its calls cost less than **19.70 USD per question**.

**Interval:** 0 wrong of 20 gives a 95 % interval of **0 % to 16.1 %**. At 16.1 %, the errors would cost **32.20 USD per question**: 20 questions do not prove that the quorum makes fewer errors.

**Not covered by our work:** 20 questions not independent and not from real traffic; reference values only on this test bench; day model replayed; no general error rate, no permanent ranking, no error bound guaranteed by a quorum.
