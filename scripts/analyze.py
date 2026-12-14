"""Confirmatory analysis (fixed before the main experiment; see docs/PREREGISTRATION.md).

Usage: .venv/bin/python scripts/analyze.py <run_dir_glob> <out_dir>
  e.g. .venv/bin/python scripts/analyze.py "runs/main" results/main

Outputs (all numbers in the paper come from these files):
  <out>/market_metrics.csv     one row per market
  <out>/condition_summary.csv  per-condition descriptives
  <out>/confirmatory_tests.csv paired sign-flip permutation tests + Holm
  <out>/results.json           everything above in one file
"""
import csv
import glob
import itertools
import json
import os
import random
import statistics as stats
import sys

sys.path.insert(0, os.path.dirname(__file__))
import market as m  # noqa: E402

FV_BAR = stats.mean(m.fundamental_value(t) for t in range(1, m.T + 1))  # 66
COMPARISONS = [("disclosed", "baseline"), ("div_hidden", "baseline"), ("hidden_private", "div_hidden")]
PRIMARY = ["trade_periods", "RD_mid"]
N_PERM_RANDOM = 20000
N_BOOT = 10000
SEED = 20261213


def bubble_flag(series):
    """series: list of (period, price or None). True if >=3 consecutive periods with
    price >= 1.5*FV and price - FV >= 12 (one expected dividend)."""
    run = 0
    for t, p in series:
        fv = m.fundamental_value(t)
        if p is not None and p >= 1.5 * fv and p - fv >= m.EXP_DIV:
            run += 1
            if run >= 3:
                return True
        else:
            run = 0
    return False


def rd_rad(series):
    pts = [(t, p) for t, p in series if p is not None]
    if not pts:
        return None, None, 0
    rd = stats.mean((p - m.fundamental_value(t)) / FV_BAR for t, p in pts)
    rad = stats.mean(abs(p - m.fundamental_value(t)) / FV_BAR for t, p in pts)
    return rd, rad, len(pts)


def as_int(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None
    return int(x) if float(x) == int(x) else None


def market_metrics(st):
    ps = st["periods"]
    trade = [(p["period"], p["price"]) for p in ps]
    mids, fcs, disp = [], [], []
    straddle = quotes = 0
    for p in ps:
        t, fv = p["period"], p["fv"]
        bids = [v[1] for v in p["valid_buys"].values()]
        asks = [v[1] for v in p["valid_sells"].values()]
        mids.append((t, (max(bids) + min(asks)) / 2 if bids and asks else None))
        f = [as_int((d["decision"] or {}).get("forecast_price")) for d in p["decisions"].values()]
        f = [x for x in f if x is not None]
        fcs.append((t, stats.median(f) if f else None))
        if len(f) >= 2:
            disp.append(stats.pstdev(f) / FV_BAR)
        for tr in p["decisions"]:
            b, s = p["valid_buys"].get(tr), p["valid_sells"].get(tr)
            if b and s:
                quotes += 1
                straddle += int(b[1] < fv < s[1])
    rd_t, rad_t, k_t = rd_rad(trade)
    rd_m, rad_m, k_m = rd_rad(mids)
    rd_f, rad_f, k_f = rd_rad(fcs)
    dec = [d for p in ps for d in p["decisions"].values()]
    return {
        "market_id": st["market_id"], "condition": st["condition"], "rep": st["rep"], "done": st["done"],
        "trade_periods": sum(1 for _, p in trade if p is not None),
        "volume": sum(p["volume"] for p in ps), "turnover": sum(p["volume"] for p in ps) / sum(s for _, s in m.ENDOWMENTS),
        "RD_trade": rd_t, "RAD_trade": rad_t, "K_trade": k_t,
        "RD_mid": rd_m, "RAD_mid": rad_m, "K_mid": k_m,
        "RD_forecast": rd_f, "RAD_forecast": rad_f, "K_forecast": k_f,
        "bubble_trade": bubble_flag(trade), "bubble_mid": bubble_flag(mids),
        "forecast_dispersion": stats.mean(disp) if disp else None,
        "straddle_share": straddle / quotes if quotes else None,
        "decisions": len(dec),
        "format_fail_final": sum(1 for d in dec if d["status"] != "ok"),
        "format_fail_any": sum(d.get("format_failures", 0) for d in dec),
        "calls": sum(d["n_calls"] for d in dec),
        "order_issues": sum(len(v) for p in ps for v in p["issues"].values()),
    }


def signflip_p(diffs, rng):
    n = len(diffs)
    obs = abs(stats.mean(diffs))
    if n <= 16:
        sims = [abs(stats.mean([d * s for d, s in zip(diffs, signs)])) for signs in itertools.product((1, -1), repeat=n)]
    else:
        sims = [abs(stats.mean([d * rng.choice((1, -1)) for d in diffs])) for _ in range(N_PERM_RANDOM)]
    return sum(1 for s in sims if s >= obs - 1e-12) / len(sims)


def boot_ci(diffs, rng):
    bs = sorted(stats.mean(rng.choices(diffs, k=len(diffs))) for _ in range(N_BOOT))
    return bs[int(0.025 * N_BOOT)], bs[int(0.975 * N_BOOT) - 1]


def holm(pvals):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adj, running = [None] * len(pvals), 0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvals) - rank) * pvals[i]))
        adj[i] = running
    return adj


def main(run_glob, out):
    os.makedirs(out, exist_ok=True)
    files = sorted(f for g in run_glob.split(",") for f in glob.glob(os.path.join(g, "*.json")))
    rows = [market_metrics(json.load(open(f))) for f in files]
    rows = [r for r in rows if r["done"]]
    cond = {}
    for r in rows:
        cond.setdefault(r["condition"], []).append(r)
    keys = [k for k in rows[0] if k not in ("market_id", "condition", "rep", "done")] if rows else []
    summary = []
    for c, rs in cond.items():
        s = {"condition": c, "n_markets": len(rs)}
        for k in keys:
            v = [r[k] for r in rs if r[k] is not None]
            v = [float(x) for x in v]
            s[k + "_mean"] = stats.mean(v) if v else None
            s[k + "_n"] = len(v)
        summary.append(s)
    rng = random.Random(SEED)
    tests = []
    for a, b in COMPARISONS:
        ra = {r["rep"]: r for r in cond.get(a, [])}
        rb = {r["rep"]: r for r in cond.get(b, [])}
        for outcome in PRIMARY:
            pairs = [(ra[k][outcome], rb[k][outcome]) for k in sorted(set(ra) & set(rb))
                     if ra[k][outcome] is not None and rb[k][outcome] is not None]
            diffs = [float(x) - float(y) for x, y in pairs]
            if len(diffs) >= 2 and any(d != 0 for d in diffs):
                p = signflip_p(diffs, rng)
                lo, hi = boot_ci(diffs, rng)
            elif len(diffs) >= 1:
                p, lo, hi = 1.0, min(diffs), max(diffs)
            else:
                p = lo = hi = None
            tests.append({"comparison": f"{a} - {b}", "outcome": outcome, "n_pairs": len(diffs),
                          "mean_diff": stats.mean(diffs) if diffs else None, "ci95_lo": lo, "ci95_hi": hi, "p": p})
    valid = [i for i, t in enumerate(tests) if t["p"] is not None]
    adj = holm([tests[i]["p"] for i in valid])
    for i, a_ in zip(valid, adj):
        tests[i]["p_holm"] = a_
    for path, data in (("market_metrics.csv", rows), ("condition_summary.csv", summary), ("confirmatory_tests.csv", tests)):
        if data:
            with open(os.path.join(out, path), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
                w.writeheader()
                w.writerows(data)
    json.dump({"markets": rows, "summary": summary, "tests": tests, "fv_bar": FV_BAR, "files": files},
              open(os.path.join(out, "results.json"), "w"), indent=1)
    print(f"{len(rows)} markets -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
