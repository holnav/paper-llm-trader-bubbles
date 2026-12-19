"""Sensitivity analysis (NOT pre-specified; decided 2026-12-14 before analysis, notebook entry
'확인 분석 범위와 보고 방식 확정'): run the frozen analyze.py unchanged on reps r1-r12 only.
Usage: .venv/bin/python scripts/sensitivity_r1_r12.py
"""
import glob
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
import analyze  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "sensitivity_r1_r12")
INP = os.path.join(OUT, "input")

if os.path.isdir(INP):
    shutil.rmtree(INP)
os.makedirs(INP)
n = 0
for f in sorted(glob.glob(os.path.join(ROOT, "runs", "main", "*.json"))):
    k = int(re.search(r"_r(\d+)\.json$", f).group(1))
    if 1 <= k <= 12:
        os.symlink(os.path.relpath(f, INP), os.path.join(INP, os.path.basename(f)))
        n += 1
assert n == 48, n
os.chdir(ROOT)  # results.json must list relative paths, not the local home folder
analyze.main(os.path.relpath(INP, ROOT), OUT)
