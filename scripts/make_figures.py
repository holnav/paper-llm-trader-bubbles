"""Figures for the paper, drawn only from runs/main/*.json and results/*/ CSVs.
Usage: .venv/bin/python scripts/make_figures.py
Colors: categorical slots 1-4 of the dataviz reference palette (light mode), fixed order per condition.
Conditions are also separated by panel/position and named in text, so identity is never color-only.
"""
import csv
import glob
import json
import os
import random
import statistics as stats
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

sys.path.insert(0, os.path.dirname(__file__))
import market as m  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "paper", "figures")
FONT = "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
font_manager.fontManager.addfont(FONT)
plt.rcParams.update({
    "font.family": font_manager.FontProperties(fname=FONT).get_name(),
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": "#9c9c9c", "axes.linewidth": 0.6,
    "xtick.color": "#555555", "ytick.color": "#555555",
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.unicode_minus": False, "savefig.dpi": 220,
})
CONDS = ["baseline", "disclosed", "div_hidden", "hidden_private"]
LABEL = {"baseline": "C1 기준", "disclosed": "C2 정체 공개",
         "div_hidden": "C3 배당분포 비공개", "hidden_private": "C4 비공개+개인 표본"}
COLOR = {"baseline": "#257de0", "disclosed": "#f47230", "div_hidden": "#00b894", "hidden_private": "#f2a600"}
INK, INK2, FVC = "#1f1f1f", "#6b6b6b", "#4a4a4a"


def load_markets():
    out = {c: [] for c in CONDS}
    for f in sorted(glob.glob(os.path.join(ROOT, "runs", "main", "*.json"))):
        s = json.load(open(f))
        out[s["condition"]].append(s)
    return out


def mid(p):
    bids = [v[1] for v in p["valid_buys"].values()]
    asks = [v[1] for v in p["valid_sells"].values()]
    return (max(bids) + min(asks)) / 2 if bids and asks else None


def fig_paths(mk):
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6), sharex=True, sharey=True)
    T = list(range(1, m.T + 1))
    fv = [m.fundamental_value(t) for t in T]
    for ax, c in zip(axes.flat, CONDS):
        for s in mk[c]:
            ys = [mid(p) for p in s["periods"]]
            ax.plot(T, [y if y is not None else float("nan") for y in ys], color=COLOR[c], lw=0.6, alpha=0.25)
        med = []
        for i in range(m.T):
            v = [mid(s["periods"][i]) for s in mk[c]]
            v = [x for x in v if x is not None]
            med.append(stats.median(v) if v else float("nan"))
        ax.plot(T, med, color=COLOR[c], lw=2.0)
        ax.plot([], [], color=INK2, lw=2.0, label="호가 중간값의 기간별 중앙값(조건 색)")
        tx = [(p["period"], p["price"]) for s in mk[c] for p in s["periods"] if p["price"] is not None]
        if tx:
            rng = random.Random(1)
            ax.scatter([t + rng.uniform(-0.15, 0.15) for t, _ in tx], [y for _, y in tx], s=14, marker="o",
                       facecolor="white", edgecolor=INK, linewidth=0.8, zorder=3, label="체결가")
        ax.step(T, fv, where="mid", color=FVC, lw=1.4, ls="--", label="내재가치")
        ax.set_title(f"{LABEL[c]}  (체결 {len(tx)}회)", color=INK, loc="left")
        ax.set_xticks(T)
        ax.set_ylim(0, 205)
    for ax in axes[1]:
        ax.set_xlabel("기간")
    for ax in axes[:, 0]:
        ax.set_ylabel("가격(점)")
    h, l = axes[1, 1].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.text(0.5, 0.955, "옅은 선: 시장별 호가 중간값(조건당 20개). 굵은 선: 기간별 중앙값.",
             ha="center", color=INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    save(fig, "fig1_paths")


def read_csv(path):
    return list(csv.DictReader(open(path)))


def fig_tests():
    main = read_csv(os.path.join(ROOT, "results", "main", "confirmatory_tests.csv"))
    sens = read_csv(os.path.join(ROOT, "results", "sensitivity_r1_r12", "confirmatory_tests.csv"))
    comps = ["disclosed - baseline", "div_hidden - baseline", "hidden_private - div_hidden"]
    clabel = {"disclosed - baseline": "C2 - C1\n(학습 지식)", "div_hidden - baseline": "C3 - C1\n(내재가치 계산 가능성)",
              "hidden_private - div_hidden": "C4 - C3\n(이질성 + 표본 정보)"}
    outs = [("trade_periods", "거래가 있었던 기간 수의 차이"), ("RD_mid", "호가 중간값 RD의 차이")]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    for ax, (o, title) in zip(axes, outs):
        for i, cp in enumerate(comps):
            y = len(comps) - 1 - i
            for rows, dy, face, lab in ((main, 0.12, INK, "확인 분석 r1–r20"), (sens, -0.12, "white", "민감도 r1–r12 (사전 지정 아님)")):
                r = next(r for r in rows if r["comparison"] == cp and r["outcome"] == o)
                d, lo, hi = float(r["mean_diff"]), float(r["ci95_lo"]), float(r["ci95_hi"])
                ax.plot([lo, hi], [y + dy, y + dy], color=INK, lw=1.2)
                ax.scatter([d], [y + dy], s=30, facecolor=face, edgecolor=INK, zorder=3,
                           label=lab if (i == 0 and o == "trade_periods") else None)
        ax.axvline(0, color=INK2, lw=0.8)
        ax.set_title(title, loc="left", color=INK)
        ax.set_yticks(range(len(comps)))
        ax.set_yticklabels([clabel[c] for c in reversed(comps)])
    fig.legend(loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.text(0.5, 0.94, "점: 짝 차이의 평균, 선: 부트스트랩 95% 구간", ha="center", color=INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.1, 1, 0.93))
    save(fig, "fig2_tests")


def fig_strips():
    rows = read_csv(os.path.join(ROOT, "results", "main", "market_metrics.csv"))
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    specs = [("trade_periods", "거래가 있었던 기간 수 (시장별)", None),
             ("forecast_dispersion", "예측 분산(표준편차/평균 내재가치, 시장별)", None)]
    for ax, (k, title, _) in zip(axes, specs):
        for i, c in enumerate(CONDS):
            vals = [float(r[k]) for r in rows if r["condition"] == c and r[k] not in ("", "None")]
            rng = random.Random(i)
            ax.scatter([i + rng.uniform(-0.18, 0.18) for _ in vals], vals, s=12, color=COLOR[c], alpha=0.8,
                       edgecolor="white", linewidth=0.5)
            mu = stats.mean(vals)
            ax.plot([i - 0.28, i + 0.28], [mu, mu], color=INK, lw=1.6)
        ax.set_xticks(range(len(CONDS)))
        ax.set_xticklabels(["C1\n기준", "C2\n정체 공개", "C3\n분포 비공개", "C4\n비공개+표본"], fontsize=8)
        ax.set_title(title, loc="left", color=INK)
        ax.grid(axis="x", visible=False)
    fig.text(0.5, 0.01, "점: 시장 하나(조건당 20개), 검은 가로선: 평균", ha="center", color=INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, "fig3_strips")


def save(fig, name):
    os.makedirs(FIG, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


if __name__ == "__main__":
    mk = load_markets()
    assert all(len(v) == 20 for v in mk.values()), {k: len(v) for k, v in mk.items()}
    fig_paths(mk)
    fig_tests()
    fig_strips()
