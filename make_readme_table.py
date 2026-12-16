"""Print the README's 'Published vs generated' HTML table from compare.csv
(rows 1, 2, 5, 99 and 100 of each group and stage)."""

import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))


def as_printed(x):
    return Decimal(repr(round(float(x), 3))).quantize(Decimal("0.01"), ROUND_HALF_UP)


print('<table>')
print('<tr><th rowspan="2">Table</th><th rowspan="2">Bracket</th><th rowspan="2">Phase Ψ</th>'
      '<th rowspan="2">Row</th><th rowspan="2">Draw</th><th colspan="3">Ra [μm]</th>'
      '<th colspan="2">The difference between the experimental value and the calculated value</th></tr>')
print('<tr><th>published</th><th>generated, 3 dp</th><th>generated, as printed</th>'
      '<th>published</th><th>generated</th></tr>')
for r in rows:
    if int(r["row_in_stage"]) in (1, 2, 5, 99, 100):
        g = float(r["Ra_generated"])
        mark = "" if r["claimed"] == "1" else " ✗"
        print(f"<tr><td>{r['table']}</td><td>{r['bracket']}</td><td>{r['stage']}</td>"
              f"<td>{r['row_in_stage']}</td><td>{r['stream_position']}</td>"
              f"<td>{r['Ra_published']}</td><td>{round(g, 3):.3f}</td>"
              f"<td>{as_printed(g)}{mark}</td><td>{r['difference_published']}</td>"
              f"<td>{float(r['difference_generated']):.6f}</td></tr>")
print('</table>')
