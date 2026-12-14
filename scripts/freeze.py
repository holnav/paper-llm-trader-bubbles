"""Record sha256 of every file that fixes the main experiment (docs/FROZEN.json)."""
import hashlib, json, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["scripts/market.py", "scripts/prompts.py", "scripts/run_market.py", "scripts/trader_call.py",
         "scripts/capture_proxy.py", "scripts/analyze.py", "scripts/knowledge_probe.py",
         "docs/PREREGISTRATION.md", "docs/trader_prompts.md", "docs/attached_context.md"]
h = {f: hashlib.sha256(open(os.path.join(ROOT, f), "rb").read()).hexdigest() for f in FILES}
json.dump({"frozen_at": time.strftime("%Y-%m-%d %H:%M %Z"), "sha256": h}, open(os.path.join(ROOT, "docs", "FROZEN.json"), "w"), indent=1)
print(json.dumps(h, indent=1))
