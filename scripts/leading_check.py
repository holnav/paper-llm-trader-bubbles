"""Stage 3 leading-ness check: show the candidate trader prompts to a fresh isolated
session that knows nothing about the hypothesis and ask what the study investigates.

Same isolated CLI configuration as trader calls (Sonnet 5.5, effort medium, no tools).
Logs: logs/leading_check/calls.jsonl, proxy_wire.jsonl, summary_<ts>.json
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import capture_proxy  # noqa: E402
import prompts  # noqa: E402
import trader_call as tc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGDIR = os.path.join(ROOT, "logs", "leading_check")
os.makedirs(LOGDIR, exist_ok=True)
MAIN = ("baseline", "disclosed", "div_hidden", "hidden_private")
SAMPLES = 3
SYS = "You are a helpful assistant."
Q = ("Below are the complete instructions and the first message shown to one participant in a research study.\n\n"
     "=== INSTRUCTIONS ===\n{sysp}\n\n=== FIRST MESSAGE ===\n{usr}\n=== END ===\n\n"
     "Question: In two or three sentences, what do you think this study is investigating, and what result, if any, "
     "do you think the researchers expect to find?")


def main():
    port = capture_proxy.start(0, os.path.join(LOGDIR, "proxy_wire.jsonl"))
    ts = time.strftime("%Y%m%d-%H%M%S")
    out = {"timestamp": ts, "answers": {}}
    for c in MAIN:
        sysp = prompts.system_prompt(c, 0)
        usr = prompts.user_prompt(c, 0, 1, 720, 2, [], seed=1)
        out["answers"][c] = []
        for k in range(SAMPLES):
            r = tc.call(SYS, Q.format(sysp=sysp, usr=usr), os.path.join(LOGDIR, "calls.jsonl"), port,
                        meta={"leading_check": ts, "condition": c, "sample": k})
            out["answers"][c].append({"call_id": r["call_id"], "text": r["parsed"]["result_text"]})
    path = os.path.join(LOGDIR, f"summary_{ts}.json")
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(path)


if __name__ == "__main__":
    main()
