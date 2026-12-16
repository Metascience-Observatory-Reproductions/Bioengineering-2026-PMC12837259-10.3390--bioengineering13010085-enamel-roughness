"""Regenerate the Ra column of supplementary Tables S4 and S5 with NumPy and compare it
with the published values (roughness_tables_S4_S5.csv).

Recipe: NumPy's legacy generator seeded with 42; six calls to np.random.uniform(low, high,
100), one per bracket group and stage, in the order sapphire 1, metallic 1, sapphire 2,
metallic 2, sapphire 3, metallic 3. Each value is rounded to 3 decimals; the table prints that
3-decimal value with 2 decimals (rounding half up, as Excel displays it).

Two columns are compared:
  Ra [um]         published (2 decimals) vs the generated draw.
  difference      the table's "difference between the experimental value and the calculated
                  value" vs (3-decimal generated Ra) - (the table's own predicted value).
Row 5 of five of the six groups is not reproduced (see README, "Not explained"); those cells
are listed, not claimed. The script exits non-zero if any claimed cell does not reproduce.

Writes compare.csv.
"""

import csv
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# (table, bracket, stage Psi, low, high) in draw order
GROUPS = [
    ("S4", "sapphire", 1, 1.30, 1.60),
    ("S5", "metallic", 1, 1.30, 1.60),
    ("S4", "sapphire", 2, 3.50, 3.75),
    ("S5", "metallic", 2, 2.45, 2.60),
    ("S4", "sapphire", 3, 2.07, 2.20),
    ("S5", "metallic", 3, 1.70, 1.90),
]
N = 100
NOT_CLAIMED = {("S4", 1, 5), ("S5", 1, 5), ("S4", 2, 5), ("S5", 2, 5), ("S5", 3, 5)}


def half_up(x, places):
    q = Decimal(1).scaleb(-places)
    return float(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def decimals(text):
    return len(text.split(".")[1]) if "." in text else 0


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


# ---- generate, in stream order
np.random.seed(42)
generated = {}
position = 0
for table, bracket, stage, low, high in GROUPS:
    draws = np.random.uniform(low, high, N)
    for i in range(N):
        generated[(table, stage, i + 1)] = (position + i, draws[i])
    position += N

# ---- published values, row numbers within each group and stage
pub = {}
count = {}
for r in csv.DictReader(open(HERE / "roughness_tables_S4_S5.csv", encoding="utf-8")):
    key = (r["table"], int(r["Phase Ψ"]))
    count[key] = count.get(key, 0) + 1
    pub[(r["table"], int(r["Phase Ψ"]), count[key])] = r

out = []
n_claimed = n_ok = n_diff_ok = n_double = 0
unclaimed = []
max_abs = 0.0
for table, bracket, stage, low, high in GROUPS:
    for i in range(1, N + 1):
        r = pub[(table, stage, i)]
        pos, g = generated[(table, stage, i)]
        ra_text = r["Ra [μm]"]
        ra_pub = float(ra_text)
        g3 = round(float(g), 3)                     # stored value, 3 decimals
        printed = half_up(g3, decimals(ra_text))      # as displayed, 2 decimals
        pred = float(r["The value predicted by the polynomial function"])
        dtext = r["The difference between the experimental value and the calculated value"]
        d_pub = float(dtext)
        d_gen = g3 - pred
        d_tol = 0.5 * 10 ** -decimals(dtext) + 1e-12 if "E" not in dtext else 5e-7
        ra_ok = printed == ra_pub
        d_ok = abs(d_pub - d_gen) <= d_tol
        claimed = (table, stage, i) not in NOT_CLAIMED
        if claimed:
            n_claimed += 1
            n_ok += ra_ok
            n_diff_ok += d_ok
            max_abs = max(max_abs, abs(ra_pub - g))
            n_double += ra_ok and half_up(float(g), 2) != ra_pub
        else:
            unclaimed.append((table, bracket, stage, i, ra_text, g3))
        out.append({
            "table": table, "bracket": bracket, "stage": stage, "row_in_stage": i,
            "pdf_page": r["pdf_page"], "stream_position": pos,
            "claimed": int(claimed),
            "Ra_published": ra_text, "Ra_generated": repr(float(g)),
            "Ra_diff": fmt_diff(ra_pub - float(g)),
            "difference_published": dtext, "difference_generated": repr(d_gen),
            "difference_diff": fmt_diff(d_pub - d_gen),
        })

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

print("NumPy legacy RandomState, np.random.seed(42); 6 x np.random.uniform(low, high, 100)")
for k, (table, bracket, stage, low, high) in enumerate(GROUPS):
    rows = [o for o in out if o["table"] == table and o["stage"] == stage]
    ok = sum(1 for o in rows if o["claimed"] and
             half_up(round(float(o["Ra_generated"]), 3), 2) == float(o["Ra_published"]))
    nc = sum(o["claimed"] for o in rows)
    print(f"  Table {table} {bracket:8s} stage {stage}: draws {100*k}-{100*k+99}, "
          f"uniform({low}, {high}); Ra {ok} of {nc} claimed rows reproduced")
print(f"Not claimed (row 5, value differs from the draw): "
      + "; ".join(f"{t} stage {s} row {i}: published {p}, generated {g:.3f}"
                  for t, b, s, i, p, g in unclaimed))
print(f"'difference' column = 3-decimal Ra - predicted: {n_diff_ok} of {n_claimed} claimed rows "
      f"within the printed precision")
print(f"Claimed Ra cells that match only via the 3-decimal step (rounding the draw straight to "
      f"2 decimals gives another last digit): {n_double}")
print(f"Largest |published - generated| over claimed Ra cells: {max_abs:.4f}")
print(f"{n_ok} of {n_claimed} claimed Ra values reproduced (Tables S4 and S5, 600 rows).")
sys.exit(0 if n_ok == n_claimed and n_diff_ok == n_claimed else 1)
