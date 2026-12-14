"""Check that the Korean and English editions of the paper contain the same numbers.
Usage: .venv/bin/python scripts/compare_numbers_ko_en.py
Exit code 0 if every check passes, 1 otherwise.

Checks
 1. generated values: values.typ vs values_en.typ — for every key, the multiset of numbers is equal
    (English month names are converted to month numbers).
 2. generated tables: tbl_X.typ vs tbl_X_en.typ — the sequence of numbers is equal.
 3. figure scripts: make_figures.py vs make_figures_en.py — identical code after replacing every string
    literal with a placeholder (same data, same computations; only labels, fonts and output folder differ).
 4. PDFs: paper/paper.pdf vs paper/paper_en.pdf — the multiset of numbers in the extracted text is equal,
    compared separately for the main text (up to Appendix A), Appendix A and Appendices B–D.
    Removed before comparison: page-number footers; in the Korean edition, the Korean translation paragraphs
    of Appendix A (omitted from the English edition by design) and the ordinal suffix "N차" (also across a line break) (1차/2차 = primary/
    secondary, written as words in English). English month names are converted to month numbers.
"""
import ast
import os
import re
import sys
from collections import Counter

from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "paper", "generated")
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], 1)}
SUP = str.maketrans({"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8",
                     "⁹": "9", "⁻": " −"})
NUM = re.compile(r"(?<![\w)\]])−?\d+(?:[.,]\d+)*|\d+(?:[.,]\d+)*")
ok = True


def nums(text, ko=False):
    t = text.translate(SUP)
    for m, i in MONTHS.items():
        t = re.sub(rf"\b{m}\b", f" {i} ", t)
    if ko:
        t = re.sub(r"\d+\s*차", " ", t)
    return [x.replace("−", "-") for x in NUM.findall(t)]


def report(name, a, b):
    global ok
    ca, cb = Counter(a), Counter(b)
    if ca == cb:
        print(f"  OK   {name}: {sum(ca.values())} numbers match")
        return
    ok = False
    print(f"  DIFF {name}: only in Korean {dict(ca - cb)}; only in English {dict(cb - ca)}")


def read_values(path):
    src = open(path, encoding="utf-8").read()
    return dict(re.findall(r'^\s+"([^"]+)": "((?:[^"\\]|\\.)*)",$', src, re.M))


def strip_strings(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            node.value = "<str>"
        if isinstance(node, ast.JoinedStr):
            node.values = [v for v in node.values if not isinstance(v, ast.Constant)]
    return ast.dump(tree)


def pdf_text(path):
    pages = []
    for i, p in enumerate(PdfReader(path).pages, 1):
        lines = p.extract_text().rstrip().split("\n")
        if lines and lines[-1].strip() == str(i):
            lines = lines[:-1]
        pages.append("\n".join(lines))
    return "\n".join(pages)


def main():
    print("1. generated values (values.typ vs values_en.typ)")
    ko, en = read_values(os.path.join(GEN, "values.typ")), read_values(os.path.join(GEN, "values_en.typ"))
    assert set(ko) == set(en), set(ko) ^ set(en)
    bad = [k for k in ko if Counter(nums(ko[k], True)) != Counter(nums(en[k]))]
    report(f"{len(ko)} keys", [n for k in sorted(ko) for n in nums(ko[k], True)], [n for k in sorted(en) for n in nums(en[k])])
    for k in bad:
        print(f"       key {k}: {ko[k]!r} vs {en[k]!r}")

    print("2. generated tables (tbl_X.typ vs tbl_X_en.typ)")
    for name in ("tbl_conditions", "tbl_tests_main", "tbl_tests_sens", "tbl_leading", "tbl_pilots"):
        a = nums(open(os.path.join(GEN, name + ".typ"), encoding="utf-8").read(), True)
        b = nums(open(os.path.join(GEN, name + "_en.typ"), encoding="utf-8").read())
        if a != b:
            global ok
            ok = False
        report(name + (" (same order)" if a == b else " (ORDER OR VALUES DIFFER)"), a, b)

    print("3. figure scripts (code identical apart from string literals)")
    same = strip_strings(os.path.join(ROOT, "scripts", "make_figures.py")) == strip_strings(os.path.join(ROOT, "scripts", "make_figures_en.py"))
    if not same:
        ok = False
    print(f"  {'OK  ' if same else 'DIFF'} make_figures.py vs make_figures_en.py")

    print("4. PDF text (paper.pdf vs paper_en.pdf)")
    kt, et = pdf_text(os.path.join(ROOT, "paper", "paper.pdf")), pdf_text(os.path.join(ROOT, "paper", "paper_en.pdf"))
    ka, kb = kt.index("부록 A. 트레이더 프롬프트 전문"), kt.index("부록 B. CLI가")
    ea, eb = et.index("Appendix A. Full trader prompts"), et.index("Appendix B. Content attached")
    k_app_a = kt[ka:kb]
    cut = k_app_a.index("한국어 번역(C1 시스템 프롬프트, 참고용)")
    k_app_a = k_app_a[:cut]
    report("main text (title to references)", nums(kt[:ka], True), nums(et[:ea]))
    report("Appendix A (trader prompts; Korean translation paragraphs excluded)", nums(k_app_a, True), nums(et[ea:eb]))
    report("Appendices B–D", nums(kt[kb:], True), nums(et[eb:]))
    report("whole paper (with the exclusions above)", nums(kt[:ka] + k_app_a + kt[kb:], True), nums(et))

    print("RESULT:", "all numbers match" if ok else "differences found")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
