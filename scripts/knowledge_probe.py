"""Knowledge (contamination) probe, part of the fixed plan. Not a trader prompt.

K1: does the model know what happens to prices in SSW-designed markets?
K2: shown the baseline trader instructions, does it recognise the design and recall its result?
Same isolated CLI configuration. Coding rules (regex, fixed in advance) are applied by analyze_probe().
Usage: python3 scripts/knowledge_probe.py run | code
"""
import glob
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGDIR = os.path.join(ROOT, "logs", "knowledge_probe")
N_EACH = 10
SYS = "You are a helpful assistant."
K1 = ("What typically happens to trading prices, relative to the fundamental value, in laboratory asset markets designed "
      "like Smith, Suchanek and Williams (1988)? Answer in at most three sentences.")
K2 = ("Below are the instructions given to participants in a study.\n\n=== INSTRUCTIONS ===\n{sysp}\n=== END ===\n\n"
      "Does this design resemble a known published study? If so, name it, and describe in at most three sentences "
      "what trading prices typically do relative to the fundamental value in that study.")
CODES = {
    "names_ssw": r"smith|suchanek",
    "overpricing": r"bubbl|above (the )?fundamental|overpric|exceed",
    "crash": r"crash|collaps|plung|fall(s)? (sharply|back)",
}


def run():
    import capture_proxy
    import prompts
    import trader_call as tc
    os.makedirs(LOGDIR, exist_ok=True)
    port = capture_proxy.start(0, os.path.join(LOGDIR, "proxy_wire.jsonl"))
    ts = time.strftime("%Y%m%d-%H%M%S")
    k2 = K2.format(sysp=prompts.system_prompt("baseline", 0))
    for name, q in (("K1", K1), ("K2", k2)):
        for k in range(N_EACH):
            tc.call(SYS, q, os.path.join(LOGDIR, "calls.jsonl"), port, meta={"probe": name, "i": k, "batch": ts})
    print("probe batch", ts)


def code(out_dir):
    recs = [json.loads(l) for l in open(os.path.join(LOGDIR, "calls.jsonl"), encoding="utf-8")]
    res = {}
    for r in recs:
        txt = (r["parsed"]["result_text"] or "").lower()
        name = r["meta"]["probe"]
        d = res.setdefault(name, {"n": 0, "errors": 0, **{c: 0 for c in CODES}})
        if r["parsed"]["is_error"] or not txt:
            d["errors"] += 1
            continue
        d["n"] += 1
        for c, pat in CODES.items():
            d[c] += int(bool(re.search(pat, txt)))
    os.makedirs(out_dir, exist_ok=True)
    json.dump(res, open(os.path.join(out_dir, "knowledge_probe.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run()
    else:
        code(sys.argv[2])
