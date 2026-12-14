#text(size: 8pt)[#table(columns: (auto, 1fr, 1fr, 1fr, 1fr), align: (x, y) => if x == 0 { left } else { center },
  stroke: (x, y) => if y == 0 { (bottom: 0.6pt) } else { none }, inset: 4pt,
  table.hline(stroke: 0.8pt),
  [*Condition*], [*Answers*], [*Names SSW*], [*Bubble / overpricing*], [*Crash*],
  [C1 Baseline], [3], [3], [3], [3],
  [C2 Disclosure], [3], [3], [3], [3],
  [C3 Hidden distribution], [3], [3], [3], [3],
  [C4 Hidden + private samples], [3], [0], [3], [0],
  table.hline(stroke: 0.8pt))]
