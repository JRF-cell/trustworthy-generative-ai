"""TD3: configuration table on the data of the day (Step 1) and in the modified case (Step 5).

Run from the repository root:
    python3 td3/build_tables.py

Reads   td1/traces-td1.csv, td1/reference-td1.csv, td3/traces-day-model.csv, td3/day-prices.csv,
        the vote of td1/skeleton-multi-llm-en.py and the routing rule of td2/C-routing/atelier-routage.py.
Writes  td3/traces-td3.csv              (TD1 traces + the 20 lines of the day model)
        td3/per-question-outcomes.csv   (outcome of each configuration on each question, Step 1)
        td3/modified-case-per-question.csv (same, modified case)
        td3/configuration-table.csv     (Step 1, data of the day)
        td3/modified-case-table.csv     (Step 5, openai/gpt-oss-120b withdrawn: HTTP 404)
No network call.
"""
import csv
import importlib.util
import sys
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
TD1 = ROOT / "td1"
TD3 = ROOT / "td3"
N_QUESTIONS = 20
WITHDRAWN = ("groq", "openai/gpt-oss-120b")
DAY_MODEL = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


skeleton = load_module("skeleton", TD1 / "skeleton-multi-llm-en.py")
routing = load_module("routing", ROOT / "td2" / "C-routing" / "atelier-routage.py")


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


td1_rows = read_csv(TD1 / "traces-td1.csv")
day_rows = read_csv(TD3 / "traces-day-model.csv")
rows = td1_rows + day_rows
references = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(TD1 / "reference-td1.csv")}
cases = sorted(references)

# Trace table with the day model added (Step 2).
with open(TD3 / "traces-td3.csv", "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(td1_rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)

# Prices of the day: USD per million tokens. N/A stays None.
prices = {}
for p in read_csv(TD3 / "day-prices.csv"):
    if p["input_usd_per_million"] != "N/A":
        prices[(p["provider"], p["model_id"])] = (
            Decimal(p["input_usd_per_million"]), Decimal(p["output_usd_per_million"]),
            p["price_date"], p["price_source"])


def trace_file(row):
    return "td3/traces-day-model.csv" if row["nature"] == "replay" else "td1/traces-td1.csv"


def calls_of(case, member, withdrawn):
    """Every call made to `member` on `case`, retries included.
    In the modified case, the withdrawn model gives one refused call (HTTP 404, no tokens)."""
    if withdrawn and member == WITHDRAWN:
        return [{"provider": member[0], "model_requested": member[1], "case_id": case,
                 "http_status": "404", "verdict": "not_executed", "value": "", "tokens_prompt": "",
                 "tokens_completion": "", "cost_native": "", "latency_ms": "", "nature": "real",
                 "withdrawn": True}]
    return [r for r in rows if r["case_id"] == case
            and (r["provider"], r["model_requested"]) == member]


def proposal(case, member, withdrawn):
    # Same rule as td2/A-quorum/vote_td2.py: the last attempt decides,
    # an error or a missing value stays in n without a vote.
    last = calls_of(case, member, withdrawn)[-1]
    ok = last["verdict"] in ("correct", "incorrect") and last["value"] != ""
    return SimpleNamespace(provider=member[0], model_requested=member[1],
                           value=int(last["value"]) if ok else None,
                           verdict="executed" if ok else "error")


def outcome(value, case):
    if value is None:
        return "abstention"
    return "correct" if value == references[case] else "incorrect"


# Routing rule of TD2: the code of td2/C-routing/atelier-routage.py chooses the model.
RESOURCE_MODEL = {
    "gpt-oss-20b": ("groq", "openai/gpt-oss-20b"),
    "gpt-oss-120b": ("groq", "openai/gpt-oss-120b"),
    "qwen3.8-27b": ("groq", "qwen/qwen3.8-27b"),
    "north-mini-code": ("openrouter", "cohere/north-mini-code:free"),
    "dots-3-note-preview": ("openrouter", "dots-studio/dots-3-note-preview:free"),
}
FAMILY = {c: fam for fam, cells in routing.FAMILY_CELLS.items() for c in cells.split(",")}


def routed_members(case, withdrawn):
    """Models called by the rule on this question, in order. A dashboard request
    (the rule's first model, no check) with no paid budget."""
    request = {"family": FAMILY[case], "use": "dashboard", "can_wait": False,
               "deadline_minutes": 120, "budget": 0.0}
    resources = [dict(r) for r in routing.RESOURCES]
    called = []
    while True:
        choice = routing.choose(request, resources)
        if choice["action"] != "run":
            return called
        member = RESOURCE_MODEL[choice["resource"].split("#")[0]]
        called.append(member)
        if not (withdrawn and member == WITHDRAWN):
            return called
        # The model is withdrawn: the call is refused, the rule takes its next model.
        for r in resources:
            if RESOURCE_MODEL[r["id"].split("#")[0]] == WITHDRAWN:
                r["available"] = False


def build_line(name, panel, k, withdrawn, per_question):
    calls, results = [], []
    for case in cases:
        if "routing rule" in name:
            members = routed_members(case, withdrawn)
            for m in members:
                calls += calls_of(case, m, withdrawn)
            value = proposal(case, members[-1], withdrawn).value if members else None
            text = " then ".join(m[1] for m in members)
        else:
            for m in panel:
                calls += calls_of(case, m, withdrawn)
            if k is None:
                value = proposal(case, panel[0], withdrawn).value
                text = ""
            else:
                d = skeleton.Orchestrateur.vote_k_sur_n(
                    None, [proposal(case, m, withdrawn) for m in panel], k)
                value = d["value"] if d["consensus"] else None
                text = f"votes: {d['votes']}"
        results.append(outcome(value, case))
        answer = "no answer" if value is None else f"{results[-1]} {value}"
        per_question[case][name] = f"{answer} ({text})" if text else answer

    attempts = len(calls)
    access_failures = [c for c in calls if c["http_status"] in ("401", "404", "429")]
    network_errors = [c for c in calls if c["http_status"] == "" and c["tokens_prompt"] == ""]
    known = [c for c in calls if c["http_status"] == "200" and c["tokens_prompt"] != ""]
    costed = [c for c in known if (c["provider"], c["model_requested"]) in prices]
    input_tokens = sum(int(c["tokens_prompt"]) for c in known)
    # Output tokens counted once: on Groq, reasoning is already inside tokens_completion.
    output_tokens = sum(int(c["tokens_completion"]) for c in known)

    subtotal = Decimal(0)
    for c in costed:
        pin, pout, _, _ = prices[(c["provider"], c["model_requested"])]
        subtotal += (int(c["tokens_prompt"]) * pin + int(c["tokens_completion"]) * pout) / Decimal(1_000_000)
    complete = len(costed) == len(known) and not network_errors
    total = subtotal if complete else None

    # Real spend: native cost when given; a refused call costs 0 (HTTP status);
    # an empty cost_native with no dated proof of the free plan stays N/A.
    spend, spend_known, evidence = Decimal(0), True, set()
    for c in calls:
        if c.get("withdrawn"):
            evidence.add("refused calls: HTTP 404 (td3/modified-case-en.md), 0")
        elif c["http_status"] in ("401", "404", "429"):
            evidence.add(f"refused calls: HTTP {c['http_status']} in {trace_file(c)}, 0")
        elif c["cost_native"] != "":
            spend += Decimal(c["cost_native"])
            evidence.add(f"{c['model_requested']}: cost_native = {c['cost_native']} in {trace_file(c)}"
                         + (" (replayed run of 2026-09-25, not a spend of the day)" if c["nature"] == "replay" else ""))
        else:
            spend_known = False
            evidence.add(f"{c['model_requested']}: cost_native empty in {trace_file(c)}, "
                         "no dated proof of the free plan in the repository")

    used = sorted({(c["provider"], c["model_requested"]) for c in known})
    price_date = "; ".join(f"{m[1]}: {prices[m][2]}" if m in prices else f"{m[1]}: N/A" for m in used)
    price_source = "; ".join(f"{m[1]}: {prices[m][3]}" if m in prices else f"{m[1]}: no paid route of the exact same model (td3/day-prices.csv)" for m in used)
    natures = {c["nature"] for c in calls}
    files = sorted({trace_file(c) for c in calls if not c.get("withdrawn")})
    if withdrawn and any(c.get("withdrawn") for c in calls):
        files.append("td3/modified-case-en.md")

    limits = ["20 questions of one test bench, not real traffic"]
    if total is None:
        missing = sorted({c["model_requested"] for c in known if c not in costed})
        limits.append(f"total N/A: no dated paid price for {', '.join(missing)}; the known subtotal is not the cost of the configuration")
        if not costed:
            limits.append("no call can be costed: the known subtotal 0 is a sum over 0 calls, not a cost of 0")
    if "replay" in natures:
        limits.append("the day model lines are replayed (run of 2026-09-25), not a consumption of the day")
    if network_errors:
        limits.append("network errors with no status and no tokens: cost N/A")
    if "routing rule" in name:
        limits.append("rule of td2/C-routing/atelier-routage.py, dashboard use: first model of the family, no check")

    def usd(x):
        return "N/A" if x is None else f"{x:.8f}"

    return {
        "configuration": name,
        "panel": " + ".join(m[1] for m in panel) if panel else "model chosen per family by the rule",
        "threshold": f"{k} of {len(panel)}" if k else "-",
        "case_ids": "C01-C20",
        "nature": "real + replay" if natures == {"real", "replay"} else natures.pop(),
        "questions_submitted": N_QUESTIONS,
        "correct": results.count("correct"),
        "incorrect": results.count("incorrect"),
        "abstentions": results.count("abstention"),
        "access_failures": len(access_failures),
        "attempts": attempts,
        "known_usage_attempts": len(known),
        "costed_attempts": len(costed),
        "coverage": f"{len(costed)}/{len(known)}",
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "elapsed_seconds": f"{sum(float(c['latency_ms']) for c in calls if c['latency_ms']) / 1000:.1f}",
        "actual_spend_usd_ex_tax": usd(spend if spend_known else None),
        "actual_spend_evidence": "; ".join(sorted(evidence)),
        "api_equivalent_usd_ex_tax": usd(total),
        "known_subtotal_usd_ex_tax": "" if total is not None else usd(subtotal),
        "api_equivalent_per_question_usd_ex_tax": usd(None if total is None else total / N_QUESTIONS),
        "price_date": price_date,
        "price_source": price_source,
        "trace_file": "; ".join(files),
        "limitations": "; ".join(limits),
    }


CONFIGURATIONS = [
    ("1. gpt-oss-20b alone", [("groq", "openai/gpt-oss-20b")], None),
    ("2. gpt-oss-120b alone", [("groq", "openai/gpt-oss-120b")], None),
    ("3. day model alone (ling-3.0-flash-sante)", [DAY_MODEL], None),
    ("4. 2-of-3 quorum of TD2", [("groq", "openai/gpt-oss-120b"), ("openrouter", "cohere/north-mini-code:free"), ("groq", "qwen/qwen3.8-27b")], 2),
    ("5. 2-of-3 quorum of the day", [("groq", "openai/gpt-oss-120b"), ("groq", "openai/gpt-oss-20b"), DAY_MODEL], 2),
    ("6. routing rule of TD2", [], None),
]

for withdrawn, out, out_questions in (
        (False, "configuration-table.csv", "per-question-outcomes.csv"),
        (True, "modified-case-table.csv", "modified-case-per-question.csv")):
    per_question = {case: {"case_id": case, "reference": references[case]} for case in cases}
    table = [build_line(name, panel, k, withdrawn, per_question) for name, panel, k in CONFIGURATIONS]
    for line in table:
        assert line["correct"] + line["incorrect"] + line["abstentions"] == N_QUESTIONS
    with open(TD3 / out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(table[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    # Outcome of each configuration on each question (evidence for every "x of 20").
    with open(TD3 / out_questions, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["case_id", "reference"] + [c[0] for c in CONFIGURATIONS], lineterminator="\n")
        writer.writeheader()
        writer.writerows(per_question[case] for case in cases)
    print(f"\n== td3/{out} ==")
    for t in table:
        print(f"{t['configuration']:45} {t['correct']:>2}/{t['incorrect']:>2}/{t['abstentions']:>2}"
              f"  attempts {t['attempts']:>2}  failures {t['access_failures']:>2}  coverage {t['coverage']:>6}"
              f"  API eq {t['api_equivalent_usd_ex_tax']:>10}  subtotal {t['known_subtotal_usd_ex_tax'] or '-':>10}"
              f"  per question {t['api_equivalent_per_question_usd_ex_tax']:>10}  real {t['actual_spend_usd_ex_tax']}")
