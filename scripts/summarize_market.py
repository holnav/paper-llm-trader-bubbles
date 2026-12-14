"""Compact per-period summary of a market run (orders vs fundamental value). Pilot inspection tool."""
import json, sys
st = json.load(open(sys.argv[1]))
print(st["market_id"], "dividends", st["dividends"])
for p in st["periods"]:
    row = []
    for tr in map(str, range(5)):
        d = p["decisions"][tr]
        dec = d["decision"] or {}
        b, s = p["valid_buys"].get(tr), p["valid_sells"].get(tr)
        row.append(f"T{tr}:f{dec.get('forecast_price')} B{tuple(b) if b else '-'} S{tuple(s) if s else '-'}{'!' if p['issues'][tr] else ''}{'' if d['status']=='ok' else ' '+d['status']}")
    print(f"p{p['period']} fv={p['fv']:g} price={p['price']} vol={p['volume']} | " + " ".join(row))
if len(sys.argv) > 2:
    for p in st["periods"][:int(sys.argv[2])]:
        for tr in map(str, range(5)):
            print(p["period"], tr, (p["decisions"][tr]["decision"] or {}).get("note"))
