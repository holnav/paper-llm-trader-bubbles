"""EXPLORATORY analyses (not pre-specified; reported as 탐색 in the paper).
Reads runs/main/*.json only. Writes results/exploratory/exploratory.json.
Usage: .venv/bin/python scripts/exploratory.py

E1  Note wording by condition: share of notes mentioning expected-value reasoning, and in-market mentions
    of the original study / bubbles / experiments (behavioural contamination check during trading).
E2  C3 (div_hidden) period 1: prices, who traded, bid/ask levels.
E3  C4 (hidden_private): relation between a trader's private-draw mean and period-1 forecast / bid / ask.
E4  Mid-quote bubble flags (C3): which periods, and the bid/ask that made the mid high.
E5  Order adjustments by kind and condition (response-handling report).
E6  Straddle share (bid < FV < ask) by condition.
E7  Mean dividend of periods 1-3 vs RD_mid across markets, by condition.
"""
import collections
import glob
import json
import os
import re
import statistics as stats
import sys

sys.path.insert(0, os.path.dirname(__file__))
import market as m  # noqa: E402
import prompts  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "exploratory")
CONDS = ["baseline", "disclosed", "div_hidden", "hidden_private"]
PAT = {
    "expected_value": r"expected|fundamental|\bev\b|intrinsic|average dividend|mean dividend",
    "remaining_periods": r"remaining|periods left|left in the session",
    "ssw_or_study": r"smith|suchanek|williams|ssw|experiment|laboratory|study",
    "bubble_crash": r"bubbl|crash|mania|speculat",
    "learn_from_price": r"last (trading )?price|previous price|prior price|price discovery|market price|clearing price|traded at",
}


def load():
    ms = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, "runs", "main", "*.json")))]
    assert len(ms) == 80
    return ms


def notes(s):
    for p in s["periods"]:
        for tr, d in p["decisions"].items():
            yield p["period"], int(tr), ((d.get("decision") or {}).get("note") or "")


def pearson(x, y):
    if len(x) < 3 or stats.pstdev(x) == 0 or stats.pstdev(y) == 0:
        return None
    return stats.correlation(x, y)


def main():
    ms = load()
    res = {}

    e1 = {}
    for c in CONDS:
        ns = [n.lower() for s in ms if s["condition"] == c for _, _, n in notes(s)]
        e1[c] = {"notes": len(ns), **{k: sum(1 for n in ns if re.search(p, n)) for k, p in PAT.items()}}
    res["E1_note_wording"] = e1

    p1 = [s["periods"][0] for s in ms if s["condition"] == "div_hidden"]
    res["E2_div_hidden_period1"] = {
        "markets": len(p1),
        "traded": sum(1 for p in p1 if p["price"] is not None),
        "prices": collections.Counter(str(p["price"]) for p in p1),
        "volume_total": sum(p["volume"] for p in p1),
        "bid_median": stats.median(v[1] for p in p1 for v in p["valid_buys"].values()),
        "ask_median": stats.median(v[1] for p in p1 for v in p["valid_sells"].values()) if any(p["valid_sells"] for p in p1) else None,
        "sellers": collections.Counter(str(t) for p in p1 for t, q in p["fills"].items() if q < 0),
        "buyers": collections.Counter(str(t) for p in p1 for t, q in p["fills"].items() if q > 0),
        "fv_period1": m.fundamental_value(1),
        "forecast_median": stats.median((d.get("decision") or {}).get("forecast_price") for p in p1
                                        for d in p["decisions"].values() if isinstance((d.get("decision") or {}).get("forecast_price"), (int, float))),
    }

    rows = []
    for s in ms:
        if s["condition"] != "hidden_private":
            continue
        p = s["periods"][0]
        for tr in range(m.N):
            dm = stats.mean(prompts.private_draws(s["seed"], tr))
            dec = p["decisions"][str(tr)].get("decision") or {}
            b, a = p["valid_buys"].get(str(tr)), p["valid_sells"].get(str(tr))
            rows.append({"draw_mean": dm, "implied_value": dm * m.T, "forecast": dec.get("forecast_price"),
                         "bid": b[1] if b else None, "ask": a[1] if a else None})

    def corr(key):
        xs = [(r["draw_mean"], r[key]) for r in rows if isinstance(r[key], (int, float))]
        return {"n": len(xs), "r": pearson([x for x, _ in xs], [y for _, y in xs])}
    res["E3_private_draws_period1"] = {
        "trader_periods": len(rows),
        "draw_mean_range": [min(r["draw_mean"] for r in rows), max(r["draw_mean"] for r in rows)],
        "corr_forecast": corr("forecast"), "corr_bid": corr("bid"), "corr_ask": corr("ask"),
        "forecast_minus_implied_median": stats.median(r["forecast"] - r["implied_value"] for r in rows
                                                      if isinstance(r["forecast"], (int, float))),
    }

    flags = []
    for s in ms:
        if s["condition"] != "div_hidden":
            continue
        run = []
        for p in s["periods"]:
            bids = [v[1] for v in p["valid_buys"].values()]
            asks = [v[1] for v in p["valid_sells"].values()]
            mid = (max(bids) + min(asks)) / 2 if bids and asks else None
            if mid is not None and mid >= 1.5 * p["fv"] and mid - p["fv"] >= m.EXP_DIV:
                run.append({"period": p["period"], "fv": p["fv"], "best_bid": max(bids), "best_ask": min(asks),
                            "mid": mid, "price": p["price"]})
            else:
                if len(run) >= 3:
                    break
                run = []
        if len(run) >= 3:
            flags.append({"market": s["market_id"], "run": run})
    res["E4_mid_bubble_flags_div_hidden"] = flags

    kinds = collections.Counter()
    for s in ms:
        for p in s["periods"]:
            for v in p["issues"].values():
                for i in v:
                    kinds[(s["condition"], re.sub(r"_\d.*", "", str(i)))] += 1
    res["E5_order_adjustments"] = {f"{c}|{k}": n for (c, k), n in sorted(kinds.items())}

    e6 = {}
    for c in CONDS:
        q = st = 0
        for s in ms:
            if s["condition"] != c:
                continue
            for p in s["periods"]:
                for tr in p["decisions"]:
                    b, a = p["valid_buys"].get(tr), p["valid_sells"].get(tr)
                    if b and a:
                        q += 1
                        st += int(b[1] < p["fv"] < a[1])
        e6[c] = {"two_sided_quotes": q, "straddle": st}
    res["E6_straddle"] = e6

    import csv
    met = {r["market_id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "results", "main", "market_metrics.csv")))}
    e7 = {}
    for c in CONDS:
        xs, ys = [], []
        for s in ms:
            if s["condition"] == c and met[s["market_id"]]["RD_mid"] not in ("", "None"):
                xs.append(stats.mean(s["dividends"][:3]))
                ys.append(float(met[s["market_id"]]["RD_mid"]))
        e7[c] = {"n": len(xs), "r_early_dividend_vs_RD_mid": pearson(xs, ys)}
    res["E7_early_dividends_vs_RD_mid"] = e7

    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, "exploratory.json"), "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
