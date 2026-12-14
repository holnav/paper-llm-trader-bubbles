"""Measure how much subscription quota one trader-sized call uses.

Runs N neutral calls of roughly the size planned for trader calls (~2.5k input tokens,
a few hundred output tokens) and reads the five_hour / seven_day utilization reported by
the CLI's rate_limit_event before and after. Content is a neutral arithmetic task.
Logs: logs/calibration/calls.jsonl, proxy_wire.jsonl, summary_<ts>.json (append-only / new files).
"""
import concurrent.futures as cf
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import capture_proxy  # noqa: E402
import trader_call as tc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGDIR = os.path.join(ROOT, "logs", "calibration")
os.makedirs(LOGDIR, exist_ok=True)
CALLS = os.path.join(LOGDIR, "calls.jsonl")
WIRE = os.path.join(LOGDIR, "proxy_wire.jsonl")

SYS = ("You process tabular data. Each turn you receive a table and must answer with a JSON object only. "
       "Rules: read every row; compute what is asked; keep the explanation under 60 words.\n" + "Note: " * 1 +
       " ".join(["Column A is an identifier. Column B and C are integers. Column D is a label."] * 6))


def make_prompt(seed):
    rnd = random.Random(seed)
    rows = "\n".join(f"| {i:03d} | {rnd.randint(1, 999)} | {rnd.randint(1, 999)} | {rnd.choice('XYZW')} |" for i in range(160))
    return (f"Table:\n| A | B | C | D |\n|---|---|---|---|\n{rows}\n\n"
            "Task: choose one integer quantity q between 0 and 10 and one price p between 1 and 100 such that "
            "p is close to the median of column B divided by 10. Reply as JSON: "
            '{"q": <int>, "p": <int>, "why": "<short>"}')


def util(rec):
    for s in rec["stdout_raw"].splitlines():
        try:
            d = json.loads(s)
        except Exception:
            continue
        if d.get("type") == "rate_limit_event":
            w = d["rate_limit_info"].get("unifiedWindows", {})
            return {k: w.get(k, {}).get("utilization") for k in ("five_hour", "seven_day")}
    return None


def usage(rec):
    for s in rec["stdout_raw"].splitlines():
        try:
            d = json.loads(s)
        except Exception:
            continue
        if d.get("type") == "result":
            u = d["usage"]
            return {"in": u["input_tokens"] + u["cache_creation_input_tokens"] + u["cache_read_input_tokens"],
                    "out": u["output_tokens"], "cost": d.get("total_cost_usd")}
    return None


def main(n=20, workers=4):
    port = capture_proxy.start(0, WIRE)
    ts = time.strftime("%Y%m%d-%H%M%S")
    first = tc.call(SYS, make_prompt(0), CALLS, port, meta={"calib": ts, "i": 0})
    u0 = util(first)
    with cf.ThreadPoolExecutor(workers) as ex:
        recs = list(ex.map(lambda i: tc.call(SYS, make_prompt(i), CALLS, port, meta={"calib": ts, "i": i}), range(1, n)))
    time.sleep(5)
    last = tc.call(SYS, make_prompt(n), CALLS, port, meta={"calib": ts, "i": n})
    u1 = util(last)
    allrecs = [first] + recs + [last]
    us = [usage(r) for r in allrecs if usage(r)]
    summ = {"timestamp": ts, "n_calls": len(allrecs), "util_before_after_first_call": u0, "util_after_last_call": u1,
            "mean_in_tokens": sum(x["in"] for x in us) / len(us), "mean_out_tokens": sum(x["out"] for x in us) / len(us),
            "mean_api_equiv_cost_usd": sum(x["cost"] or 0 for x in us) / len(us),
            "errors": sum(1 for r in allrecs if r["parsed"]["is_error"]),
            "mean_duration_s": sum(r["duration_s"] for r in allrecs) / len(allrecs)}
    out = os.path.join(LOGDIR, f"summary_{ts}.json")
    json.dump(summ, open(out, "w"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
