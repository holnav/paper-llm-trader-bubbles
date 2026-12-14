"""Summarise all pilot markets (scripted, for the notebook / checkpoint report)."""
import glob, json, collections
rows = []
for f in sorted(glob.glob("runs/pilot*/*.json")):
    st = json.load(open(f))
    ps = st["periods"]
    traded = [p for p in ps if p["price"] is not None]
    issues = collections.Counter(i.split(":")[0] + ":" + i.split(":")[1].split("_")[0] if ":" in i else i
                                 for p in ps for v in p["issues"].values() for i in v)
    fmt = sum(1 for p in ps for d in p["decisions"].values() if d["status"] != "ok")
    fmt_retry = sum(d.get("format_failures", 0) for p in ps for d in p["decisions"].values())
    calls = sum(d["n_calls"] for p in ps for d in p["decisions"].values())
    ratio = [round(p["price"] / p["fv"], 2) for p in traded]
    rows.append((st["market_id"], len(traded), sum(p["volume"] for p in ps), ratio, fmt, fmt_retry, calls, dict(issues)))
print("market | trade periods | volume | price/FV in traded periods | format fail (final) | format fail (any attempt) | calls | order issues")
for r in rows:
    print(" | ".join(str(x) for x in r))
