"""Generate docs/trader_prompts.md from scripts/prompts.py (so the document is never hand-copied)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import prompts as p
import market as m
out = ["# 트레이더 프롬프트 원문 (scripts/prompts.py에서 자동 생성)\n",
       "조건 ③ `disclosed`의 첫 문장은 제약 3(가설·기대 행동 단서 금지)의 **의도된 예외**이며 사용자 승인을 받았다.\n",
       "시스템 프롬프트 앞뒤에 Claude Code가 자동으로 붙이는 내용은 docs/attached_context.md 참조.\n"]
for c in p.CONDITIONS:
    traders = [0, 3] if c == "no_resale" else [0]
    for tr in traders:
        out.append(f"\n## 조건 `{c}` — 시스템 프롬프트 (트레이더 {tr+1}{', 역할 ' + p.role(c, tr) if p.role(c, tr) != 'both' else ''})\n")
        out.append("```text\n" + p.system_prompt(c, tr) + "\n```\n")
    hist = [{"period": 1, "price": 95, "volume": 3, "dividend": 14, "fills": {"0": 1}},
            {"period": 2, "price": None, "volume": 0, "dividend": 0, "fills": {}}]
    out.append(f"\n### 조건 `{c}` — 사용자 메시지 예시 (트레이더 1, 3기간, 가상의 이력)\n")
    out.append("```text\n" + p.user_prompt(c, 0, 3, 640, 3, hist, seed=1) + "\n```\n")
out.append("\n## 첫 기간 사용자 메시지 예시 (기준 조건)\n```text\n" + p.user_prompt("baseline", 0, 1, 720, 2, []) + "\n```\n")
open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "trader_prompts.md"), "w").write("\n".join(out))
print("written")
