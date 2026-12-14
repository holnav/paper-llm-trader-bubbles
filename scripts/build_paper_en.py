"""Build paper/paper_en.pdf (English edition) from paper/main_en.typ
(after paper_values.py and make_figures_en.py). The Korean edition is built separately by build_paper.py.
Usage: .venv/bin/python scripts/build_paper_en.py
"""
import os

import typst

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
typst.compile(os.path.join(ROOT, "paper", "main_en.typ"), output=os.path.join(ROOT, "paper", "paper_en.pdf"), root=ROOT)
print("wrote paper/paper_en.pdf")
