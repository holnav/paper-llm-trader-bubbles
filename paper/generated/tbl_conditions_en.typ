#text(size: 6.8pt)[#table(columns: (auto,) + (1fr,) * 10, align: (x, y) => if x == 0 { left } else { center },
  stroke: (x, y) => if y == 0 { (bottom: 0.6pt) } else { none }, inset: 4pt,
  table.hline(stroke: 0.8pt),
  [*Condition*], [*Periods \ with trade*], [*Volume*], [*RD \ (price)*], [*RD \ (midpoint)*], [*RAD \ (midpoint)*], [*RD \ (forecast)*], [*Forecast \ dispersion*], [*Straddle \ share*], [*Bubble flag \ (price)*], [*Bubble flag \ (midpoint)*],
  [C1 Baseline], [0.05], [0.10], [−0.18 (n=1)], [−0.011], [0.015], [−0.032], [0.028], [1.00], [0/20], [0/20],
  [C2 Disclosure], [0.05], [0.10], [−0.12 (n=1)], [−0.029], [0.030], [−0.033], [0.024], [0.98], [0/20], [0/20],
  [C3 Hidden distribution], [1.00], [3.70], [−1.19 (n=19)], [−0.314], [0.474], [−0.480], [0.055], [0.38], [0/20], [3/20],
  [C4 Hidden + private samples], [3.75], [11.65], [−0.21], [−0.052], [0.213], [−0.054], [0.194], [0.32], [0/20], [0/20],
  table.hline(stroke: 0.8pt))]
