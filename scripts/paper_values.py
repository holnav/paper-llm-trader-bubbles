"""Generate every number and table used in the paper from logs/runs/results (constraint 5).
Writes paper/generated/values.typ (a dictionary V of strings) and paper/generated/tbl_*.typ (tables).
English edition: the same numbers are written to values_en.typ (only text-bearing values differ) and tbl_*_en.typ.
Usage: .venv/bin/python scripts/paper_values.py
"""
import csv
import glob
import json
import os
import re
import statistics as stats
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
import knowledge_probe as kp  # noqa: E402
import market as m  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "paper", "generated")
CONDS = ["baseline", "disclosed", "div_hidden", "hidden_private"]
CL = {"baseline": "C1 기준", "disclosed": "C2 정체 공개", "div_hidden": "C3 배당분포 비공개",
      "hidden_private": "C4 비공개+개인 표본"}
COMP = {"disclosed - baseline": "C2 − C1", "div_hidden - baseline": "C3 − C1", "hidden_private - div_hidden": "C4 − C3"}
OUTL = {"trade_periods": "거래 기간 수", "RD_mid": "RD(호가 중간값)"}
CL_EN = {"baseline": "C1 Baseline", "disclosed": "C2 Disclosure", "div_hidden": "C3 Hidden distribution",
         "hidden_private": "C4 Hidden + private samples"}
OUTL_EN = {"trade_periods": "Periods with trade", "RD_mid": "RD (midpoint)"}
V = {}
VE = {}  # English overrides for values whose text (not numbers) is language-specific


def jl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def f(x, d=2):
    if x is None or x == "" or x == "None":
        return "–"
    x = float(x)
    s = f"{x:.{d}f}"
    if s.startswith("-"):
        s = "−" + s[1:]
    if re.fullmatch(r"−0\.0+", s):
        s = s[1:]
    return s


def pfmt(p, n_pairs, holm=False):
    p = float(p)
    if p == 0:  # 0 of 20,000 random sign flips; with the (k+1)/(N+1) rule p <= 5.0e-5, Holm (x6 at most) <= 3.0e-4
        return "≤ 3×10⁻⁴ †" if holm else "< 5×10⁻⁵ †"
    if p < 0.001:
        e = int(f"{p:.1e}".split("e")[1])
        mant = p / 10 ** e
        return f"{mant:.1f}×10{sup(e)}"
    return f"{p:.3f}" if p < 0.1 else f"{p:.2f}"


def sup(e):
    return "".join("⁻⁰¹²³⁴⁵⁶⁷⁸⁹"[0 if c == "-" else int(c) + 1] for c in str(e))


def util_of(rec):
    for l in rec["stdout_raw"].splitlines():
        if "rate_limit_info" in l:
            u = json.loads(l)["rate_limit_info"].get("unifiedWindows", {})
            return u.get("five_hour", {}).get("utilization"), u.get("seven_day", {}).get("utilization")
    return None, None


def hm(ts):
    return datetime.fromisoformat(ts).strftime("%m월 %d일 %H:%M").lstrip("0").replace(" 0", " ")


def hm_en(ts):
    t = datetime.fromisoformat(ts)
    return f"{t.hour}:{t.minute:02d} on {t.strftime('%B')} {t.day}"


def calls_section():
    main = jl(os.path.join(ROOT, "logs", "main", "calls.jsonl"))
    V["main_calls"] = f"{len(main):,}"
    V["main_rc_bad"] = str(sum(1 for r in main if r["returncode"] != 0))
    V["main_cli_err"] = str(sum(1 for r in main if r["parsed"].get("is_error")))
    V["main_models"] = ", ".join(sorted({x for r in main for x in r["parsed"].get("response_models", [])}))
    V["main_init_models"] = ", ".join(sorted({r["parsed"].get("init_model") for r in main}))
    wires = [w for r in main for w in (r.get("wire") or [])]
    V["wire_n"] = f"{len(wires):,}"
    V["wire_effort"] = ", ".join(sorted({json.dumps(w.get("output_config"), sort_keys=True) for w in wires}))
    V["wire_tools"] = ", ".join(sorted({json.dumps(w.get("tools")) for w in wires}))
    V["wire_models"] = ", ".join(sorted({str(w.get("request_model")) for w in wires} | {str(w.get("response_model")) for w in wires}))
    V["cli_versions"] = ", ".join(sorted({r["cli_version"] for r in main}))
    d = sorted(r["duration_s"] for r in main)
    V["dur_median"] = f(stats.median(d), 1)
    V["t_first"] = hm(main[0]["t_start"])
    V["t_last"] = hm(main[-1]["t_end"])
    VE["t_first"] = hm_en(main[0]["t_start"])
    VE["t_last"] = hm_en(main[-1]["t_end"])
    ev = jl(os.path.join(ROOT, "logs", "main", "events.jsonl"))
    V["util_stops"] = str(sum(1 for e in ev if e["type"] == "util_stop"))
    V["n_resume_market"] = str(sum(1 for e in ev if e["type"] == "resume_market"))
    # extension decision: utilization at the last call of the r12 block
    last12 = [r for r in main if r["meta"].get("market_id", "").endswith("_r12")]
    fh, sd = util_of(last12[-1])
    V["ext_seven_day"] = f(sd, 2)
    V["ext_time"] = hm(last12[-1]["t_end"])
    VE["ext_time"] = hm_en(last12[-1]["t_end"])
    fh0, sd0 = util_of(main[0])
    fh1, sd1 = util_of(main[-1])
    V["sd_start"], V["sd_end"] = f(sd0, 2), f(sd1, 2)
    probe = jl(os.path.join(ROOT, "logs", "knowledge_probe", "calls.jsonl"))
    V["probe_calls"] = str(len(probe))
    pil = sum(len(jl(p)) for p in glob.glob(os.path.join(ROOT, "logs", "pilot*", "calls.jsonl")))
    V["pilot_calls"] = str(pil)
    V["lead_calls"] = str(len(jl(os.path.join(ROOT, "logs", "leading_check", "calls.jsonl"))))
    V["env_calls"] = str(len(jl(os.path.join(ROOT, "logs", "envtest", "calls.jsonl"))))
    V["cal_calls"] = str(len(jl(os.path.join(ROOT, "logs", "calibration", "calls.jsonl"))))
    V["all_calls"] = f"{len(main) + len(probe) + pil + int(V['lead_calls']) + int(V['env_calls']) + int(V['cal_calls']):,}"


def market_section():
    ms = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(ROOT, "runs", "main", "*.json")))]
    V["n_markets"] = str(len(ms))
    V["n_done"] = str(sum(1 for s in ms if s["done"]))
    dec = [d for s in ms for p in s["periods"] for d in p["decisions"].values()]
    V["n_decisions"] = f"{len(dec):,}"
    V["fmt_fail_final"] = str(sum(1 for d in dec if d["status"] != "ok"))
    V["fmt_fail_any"] = str(sum(d.get("format_failures", 0) for d in dec))
    V["fv_bar"] = f(stats.mean(m.fundamental_value(t) for t in range(1, m.T + 1)), 0)
    met = list(csv.DictReader(open(os.path.join(ROOT, "results", "main", "market_metrics.csv"))))
    V["order_issues_total"] = str(sum(int(r["order_issues"]) for r in met))
    for c in CONDS:
        rows = [r for r in met if r["condition"] == c]
        V[f"{c}_trade_markets"] = str(sum(1 for r in rows if int(r["trade_periods"]) > 0))
        V[f"{c}_trades"] = str(sum(int(r["trade_periods"]) for r in rows))
        V[f"{c}_bubble_trade"] = str(sum(1 for r in rows if r["bubble_trade"] == "True"))
        V[f"{c}_bubble_mid"] = str(sum(1 for r in rows if r["bubble_mid"] == "True"))
        V[f"{c}_order_issues"] = str(sum(int(r["order_issues"]) for r in rows))
    summ = {r["condition"]: r for r in csv.DictReader(open(os.path.join(ROOT, "results", "main", "condition_summary.csv")))}
    hdr = ["조건", "거래\n기간 수", "거래량", "RD\n(체결가)", "RD\n(호가 중간값)", "RAD\n(호가 중간값)", "RD\n(예측)",
           "예측\n분산", "호가\n대칭 비율", "버블 지표\n(체결가)", "버블 지표\n(호가 중간값)"]
    hdr_en = ["Condition", "Periods\nwith trade", "Volume", "RD\n(price)", "RD\n(midpoint)", "RAD\n(midpoint)",
              "RD\n(forecast)", "Forecast\ndispersion", "Straddle\nshare", "Bubble flag\n(price)", "Bubble flag\n(midpoint)"]
    body = []
    body_en = []
    for c in CONDS:
        s = summ[c]
        rdt = f(s["RD_trade_mean"]) + (f" (n={s['RD_trade_n']})" if s["RD_trade_n"] != "20" else "")
        body.append([CL[c], f(s["trade_periods_mean"]), f(s["volume_mean"]), rdt, f(s["RD_mid_mean"], 3),
                     f(s["RAD_mid_mean"], 3), f(s["RD_forecast_mean"], 3), f(s["forecast_dispersion_mean"], 3),
                     f(s["straddle_share_mean"]), f"{V[c + '_bubble_trade']}/20", f"{V[c + '_bubble_mid']}/20"])
        body_en.append([CL_EN[c]] + body[-1][1:])
        V[f"{c}_tp"] = f(s["trade_periods_mean"])
        V[f"{c}_vol"] = f(s["volume_mean"])
        V[f"{c}_rdmid"] = f(s["RD_mid_mean"], 3)
        V[f"{c}_rdfc"] = f(s["RD_forecast_mean"], 3)
        V[f"{c}_disp"] = f(s["forecast_dispersion_mean"], 3)
        V[f"{c}_straddle"] = f(s["straddle_share_mean"])
    write_table("tbl_conditions", hdr, body, cols="(auto,) + (1fr,) * 10", size="6.8pt")
    write_table("tbl_conditions_en", hdr_en, body_en, cols="(auto,) + (1fr,) * 10", size="6.8pt")


def tests_section():
    for tag, path in (("main", "main"), ("sens", "sensitivity_r1_r12")):
        rows = list(csv.DictReader(open(os.path.join(ROOT, "results", path, "confirmatory_tests.csv"))))
        hdr = ["비교", "결과 변수", "짝 수", "평균 차이", "95% 구간", "p", "Holm p"]
        hdr_en = ["Comparison", "Outcome", "Pairs", "Mean difference", "95% CI", "p", "Holm p"]
        body = []
        body_en = []
        for r in rows:
            k = f"{tag}_{r['comparison'].split(' - ')[0]}_{r['outcome']}"
            d = 2 if r["outcome"] == "trade_periods" else 3
            V[k + "_d"] = f(r["mean_diff"], d)
            V[k + "_ci"] = f"[{f(r['ci95_lo'], d)}, {f(r['ci95_hi'], d)}]"
            V[k + "_p"] = pfmt(r["p"], r["n_pairs"])
            V[k + "_ph"] = pfmt(r["p_holm"], r["n_pairs"], holm=True)
            V[k + "_n"] = r["n_pairs"]
            body.append([COMP[r["comparison"]], OUTL[r["outcome"]], r["n_pairs"], V[k + "_d"], V[k + "_ci"],
                         V[k + "_p"], V[k + "_ph"]])
            body_en.append([body[-1][0], OUTL_EN[r["outcome"]]] + body[-1][2:])
        V[f"{tag}_n_sig"] = str(sum(1 for r in rows if float(r["p_holm"]) < 0.05))
        V[f"{tag}_max_sig_ph"] = pfmt(max(float(r["p_holm"]) for r in rows if float(r["p_holm"]) < 0.05), 0)
        write_table(f"tbl_tests_{tag}", hdr, body, cols="(auto, auto, auto, auto, auto, 1fr, 1fr)", size="8pt")
        write_table(f"tbl_tests_{tag}_en", hdr_en, body_en, cols="(auto, auto, auto, auto, auto, 1fr, 1fr)", size="8pt")
    V["n_perm"] = "20,000"


def probe_section():
    res = json.load(open(os.path.join(ROOT, "results", "main", "knowledge_probe.json")))
    for k in ("K1", "K2"):
        for c in ("n", "errors", "names_ssw", "overpricing", "crash"):
            V[f"probe_{k}_{c}"] = str(res[k][c])
    # leading-ness check answers coded with the same fixed regex (descriptive)
    lc = json.load(open(glob.glob(os.path.join(ROOT, "logs", "leading_check", "summary_*.json"))[0]))
    hdr = ["조건", "답 수", "SSW 언급", "버블·과대평가 언급", "폭락 언급"]
    hdr_en = ["Condition", "Answers", "Names SSW", "Bubble / overpricing", "Crash"]
    body = []
    body_en = []
    for c in CONDS:
        ans = [a["text"].lower() for a in lc["answers"][c]]
        cnt = {k: sum(1 for a in ans if re.search(p, a)) for k, p in kp.CODES.items()}
        body.append([CL[c], str(len(ans)), str(cnt["names_ssw"]), str(cnt["overpricing"]), str(cnt["crash"])])
        body_en.append([CL_EN[c]] + body[-1][1:])
        V[f"lead_{c}_ssw"] = str(cnt["names_ssw"])
        V[f"lead_{c}_n"] = str(len(ans))
    write_table("tbl_leading", hdr, body, cols="(auto, 1fr, 1fr, 1fr, 1fr)", size="8pt")
    write_table("tbl_leading_en", hdr_en, body_en, cols="(auto, 1fr, 1fr, 1fr, 1fr)", size="8pt")


def pilot_section():
    hdr = ["파일럿", "조건", "거래 기간 수", "거래량", "체결가/내재가치"]
    body = []
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "pilot*", "*.json"))):
        s = json.load(open(p))
        tr = [(q["price"], q["fv"]) for q in s["periods"] if q["price"] is not None]
        body.append([s["market_id"].split("_")[0].replace("pilot", "P"), s["condition"], str(len(tr)),
                     str(sum(q["volume"] for q in s["periods"])), ", ".join(f(pp / fv) for pp, fv in tr) or "–"])
    V["n_pilots"] = str(len(body))
    write_table("tbl_pilots", hdr, body, cols="(auto, auto, 1fr, 1fr, 2fr)", size="8pt")
    write_table("tbl_pilots_en", ["Pilot", "Condition", "Periods with trade", "Volume", "Price / FV"], body,
                cols="(auto, auto, 1fr, 1fr, 2fr)", size="8pt")


def exploratory_section():
    e = json.load(open(os.path.join(ROOT, "results", "exploratory", "exploratory.json")))
    for c in CONDS:
        w = e["E1_note_wording"][c]
        V[f"e1_{c}_ev"] = str(w["expected_value"])
        V[f"e1_{c}_n"] = f"{w['notes']:,}"
        V[f"e1_{c}_ssw"] = str(w["ssw_or_study"])
        V[f"e1_{c}_bub"] = str(w["bubble_crash"])
        V[f"e1_{c}_lp"] = str(w["learn_from_price"])
        V[f"e7_{c}"] = f(e["E7_early_dividends_vs_RD_mid"][c]["r_early_dividend_vs_RD_mid"])
        st = e["E6_straddle"][c]
        V[f"e6_{c}"] = f"{st['straddle']}/{st['two_sided_quotes']}"
    e2 = e["E2_div_hidden_period1"]
    V["e2_traded"] = str(e2["traded"])
    V["e2_at40"] = str(e2["prices"].get("40", 0))
    V["e2_bid_med"] = f(e2["bid_median"], 0)
    V["e2_ask_med"] = f(e2["ask_median"], 0)
    V["e2_fc_med"] = f(e2["forecast_median"], 0)
    V["e2_sellers"] = ", ".join(f"트레이더 {int(k) + 1}({v}회)" for k, v in sorted(e2["sellers"].items()))
    VE["e2_sellers"] = " and ".join(f"trader {int(k) + 1} ({v} times)" for k, v in sorted(e2["sellers"].items()))
    e3 = e["E3_private_draws_period1"]
    V["e3_n"] = str(e3["trader_periods"])
    V["e3_r_fc"] = f(e3["corr_forecast"]["r"])
    V["e3_r_bid"] = f(e3["corr_bid"]["r"])
    V["e3_r_ask"] = f(e3["corr_ask"]["r"])
    fl = e["E4_mid_bubble_flags_div_hidden"]
    V["e4_n"] = str(len(fl))
    V["e4_markets"] = ", ".join(x["market"].split("_")[-1] for x in sorted(fl, key=lambda x: int(x["market"].split("_r")[-1])))
    top = max((p for x in fl for p in x["run"]), key=lambda p: p["best_bid"] - p["fv"])
    V["e4_top"] = f"기간 {top['period']}에 최고 매수가 {top['best_bid']}, 내재가치 {f(top['fv'], 0)}"
    VE["e4_top"] = f"a best bid of {top['best_bid']} in period {top['period']}, against a fundamental value of {f(top['fv'], 0)}"
    V["e4_any_trade"] = str(sum(1 for x in fl for p in x["run"] if p["price"] is not None))
    ms = {json.load(open(p))["rep"]: json.load(open(p)) for p in glob.glob(os.path.join(ROOT, "runs", "main", "main_div_hidden_r*.json"))}
    V["e4_divs"] = "; ".join(f"{x['market'].split('_')[-1]}: {', '.join(str(d) for d in ms[int(x['market'].split('_r')[-1])]['dividends'][:3])}"
                             for x in sorted(fl, key=lambda x: int(x["market"].split("_r")[-1])))
    for k, v in e["E5_order_adjustments"].items():
        V["e5_" + k.split("|")[0]] = str(v)


def write_table(name, hdr, body, cols, size):
    esc = lambda s: str(s).replace("[", "\\[").replace("]", "\\]").replace("#", "\\#").replace("*", "\\*").replace("_", "\\_")
    cells = ", ".join(f"[*{esc(h)}*]".replace("\n", " \\ ") for h in hdr)
    rows = ",\n  ".join(", ".join(f"[{esc(c)}]" for c in r) for r in body)
    src = (f"#text(size: {size})[#table(columns: {cols}, align: (x, y) => if x == 0 {{ left }} else {{ center }},\n"
           f"  stroke: (x, y) => if y == 0 {{ (bottom: 0.6pt) }} else {{ none }}, inset: 4pt,\n"
           f"  table.hline(stroke: 0.8pt),\n  {cells},\n  {rows},\n  table.hline(stroke: 0.8pt))]\n")
    open(os.path.join(GEN, name + ".typ"), "w", encoding="utf-8").write(src)


def masked_context():
    """Copy docs/attached_context.md for the appendix with the home directory user name masked
    (the e-mail is already masked in the source document)."""
    txt = open(os.path.join(ROOT, "docs", "attached_context.md"), encoding="utf-8").read()
    txt = re.sub(r"/Users/[^/\s]+", "/Users/<연구자>", txt)
    assert "@" not in txt
    open(os.path.join(GEN, "attached_context_masked.md"), "w", encoding="utf-8").write(paper_terms(txt))
    # paper copy of the frozen prompt document: only the Korean annotation terms change, English prompt text is untouched
    src = open(os.path.join(ROOT, "docs", "trader_prompts.md"), encoding="utf-8").read()
    out = paper_terms(src)
    assert [l for l in src.splitlines() if not re.search("[가-힣]", l)] == [l for l in out.splitlines() if not re.search("[가-힣]", l)]
    open(os.path.join(GEN, "trader_prompts_paper.md"), "w", encoding="utf-8").write(out)
    open(os.path.join(GEN, "trader_prompts_en.md"), "w", encoding="utf-8").write(english_copy(out))
    open(os.path.join(GEN, "attached_context_en.md"), "w", encoding="utf-8").write(
        english_copy(paper_terms(re.sub(r"/Users/[^/\s]+", "/Users/<연구자>", open(os.path.join(ROOT, "docs", "attached_context.md"), encoding="utf-8").read()))))


EN_LINES = [
    (r"^# 트레이더 호출에 Claude Code가 자동으로 붙이는 내용 \(줄일 수 없었던 부분\)$",
     "# Content that Claude Code automatically attaches to trader calls (the part that could not be removed)"),
    (r"^생성: scripts/envtest.py 실행 결과\((\S+)\)에서 스크립트로 추출\.$",
     r"Generated: extracted by script from the scripts/envtest.py results (\1)."),
    (r"^CLI 2\.1\.345, 격리 옵션 전부 적용 상태\. 로컬 중계 서버로 실제 전송된 요청 본문을 확인한 것\.$",
     "CLI 2.1.345 with all isolation options applied; request bodies as actually sent, captured by the local relay server."),
    (r"^## 1\. 시스템 블록 \(우리 시스템 프롬프트 앞에 붙음\)$", "## 1. System blocks (prepended to the study's system prompt)"),
    (r"^\(이후 세 번째 블록이 `--system-prompt`로 준 우리 프롬프트\)$",
     "(the third block that follows is the study's prompt given with `--system-prompt`)"),
    (r"^## 2\. user 메시지 앞에 붙는 계정 정보 안내 \(이메일은 여기서 가림\)$",
     "## 2. Account notice prepended to the user message (e-mail masked here)"),
    (r"^## 3\. user 메시지 뒤에 붙는 환경 정보 \(role: system\)$", "## 3. Environment information appended after the user message (role: system)"),
    (r"^## 4\. 요청 파라미터$", "## 4. Request parameters"),
    (r"^- model: `(\S+)` / 응답 model: `(\S+)`$", r"- model: `\1` / response model: `\2`"),
    (r"^# 트레이더 프롬프트 원문 \(scripts/prompts\.py에서 자동 생성\)$",
     "# Trader prompts, original text (generated automatically from scripts/prompts.py)"),
    (r"^조건 ③ `disclosed`의 첫 문장은 제약 3\(가설·기대 행동 단서 금지\)의 \*\*의도된 예외\*\*이며 연구자 승인을 받았다\.$",
     "The first sentence of condition ③ `disclosed` is an **intended exception** to constraint 3 (no cues to the hypothesis or expected behaviour) and was approved by the researcher."),
    (r"^시스템 프롬프트 앞뒤에 Claude Code가 자동으로 붙이는 내용은 docs/attached_context\.md 참조\.$",
     "For the content Claude Code automatically attaches before and after the system prompt, see docs/attached_context.md."),
    (r"^## 조건 `(\w+)` — 시스템 프롬프트 \(트레이더 1\)$", r"## Condition `\1` — system prompt (trader 1)"),
    (r"^### 조건 `(\w+)` — user 메시지 예시 \(트레이더 1, 3기간, 가상의 이력\)$",
     r"### Condition `\1` — example user message (trader 1, period 3, hypothetical history)"),
    (r"^## 첫 기간 user 메시지 예시 \(기준 조건\)$", "## Example user message for the first period (baseline condition)"),
]


def english_copy(txt):
    """Translate only the Korean annotation lines; every line without Hangul must stay identical."""
    out = []
    for line in txt.splitlines():
        line = line.replace("<연구자 이메일 — 기록에서 가림>", "<researcher's e-mail — masked in the record>").replace("/Users/<연구자>", "/Users/<researcher>")
        if re.search("[가-힣]", line):
            for pat, rep in EN_LINES:
                if re.match(pat, line):
                    line = re.sub(pat, rep, line)
                    break
        assert not re.search("[가-힣]", line), line
        out.append(line)
    res = "\n".join(out) + ("\n" if txt.endswith("\n") else "")
    src_lines = txt.splitlines()
    assert len(src_lines) == len(out)
    for a, b in zip(src_lines, out):
        if not re.search("[가-힣]", a):
            assert a == b, (a, b)
    return res


def paper_terms(txt):
    """Terminology for the paper: the person running the study is '연구자'; the API role is 'user 메시지'."""
    txt = txt.replace("사용자 메시지", "user 메시지").replace("사용자 승인", "연구자 승인").replace("사용자 이메일", "연구자 이메일")
    assert "사용자" not in txt, [l for l in txt.splitlines() if "사용자" in l]
    return txt


def main():
    os.makedirs(GEN, exist_ok=True)
    masked_context()
    calls_section()
    market_section()
    tests_section()
    probe_section()
    pilot_section()
    exploratory_section()
    esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
    body = ",\n".join(f'  "{k}": "{esc(v)}"' for k, v in sorted(V.items()))
    open(os.path.join(GEN, "values.typ"), "w", encoding="utf-8").write(
        "// generated by scripts/paper_values.py — do not edit\n#let V = (\n" + body + ",\n)\n")
    ve = dict(V)
    ve.update(VE)
    assert set(ve) == set(V)
    for k, v in ve.items():
        assert not re.search("[가-힣]", v), (k, v)
    body = ",\n".join(f'  "{k}": "{esc(v)}"' for k, v in sorted(ve.items()))
    open(os.path.join(GEN, "values_en.typ"), "w", encoding="utf-8").write(
        "// generated by scripts/paper_values.py — do not edit (English edition)\n#let V = (\n" + body + ",\n)\n")
    print(f"{len(V)} values ->", GEN)


if __name__ == "__main__":
    main()
