"""Build paper/paper.pdf from paper/main.typ (after paper_values.py and make_figures.py).
Usage: .venv/bin/python scripts/build_paper.py
"""
import os

import typst

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
typst.compile(os.path.join(ROOT, "paper", "main.typ"), output=os.path.join(ROOT, "paper", "paper.pdf"), root=ROOT)
print("wrote paper/paper.pdf")
