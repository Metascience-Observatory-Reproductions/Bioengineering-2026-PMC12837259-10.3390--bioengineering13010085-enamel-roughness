"""Consistency checks on supplementary Tables S4 and S5 that need no random-number generator.

Reads roughness_tables_S4_S5.csv (the transcription) and, if present, figure_comparison.csv
(written by make_overlays.py). Prints numbered observations.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
RA = "Ra [μm]"
CAP = "Ratio Ca/P"
PSI = "Phase Ψ"
PRED = "The value predicted by the polynomial function"
DIFF = "The difference between the experimental value and the calculated value"

rows = list(csv.DictReader(open(HERE / "roughness_tables_S4_S5.csv", encoding="utf-8")))
NAME = {"S4": "sapphire", "S5": "metallic"}
# Equation (3) coefficients, Section 3.4 of the paper
COEF = {"S4": (0.559243488, -1.923881998, -1.844730715, 7.748247957, -2.860790627),
        "S5": (0.554969185, -1.989780345, -0.895096095, 3.777313707, 0.309852196)}
# "The mean Ra value measured within the analyzed zone was ..." (Figure 8 and 9 captions)
CAPTION = {("S4", 1): 1.4, ("S4", 2): 3.55, ("S4", 3): 2.11,
           ("S5", 1): 1.35, ("S5", 2): 2.49, ("S5", 3): 1.73}
BOUNDS = {("S4", 1): (1.30, 1.60), ("S5", 1): (1.30, 1.60), ("S4", 2): (3.50, 3.75),
          ("S5", 2): (2.45, 2.60), ("S4", 3): (2.07, 2.20), ("S5", 3): (1.70, 1.90)}


def col(t, ph, name):
    return np.array([float(r[name]) for r in rows if r["table"] == t and r[PSI] == str(ph)])


def welch_anova(groups):
    k = len(groups)
    n = np.array([len(g) for g in groups], float)
    m = np.array([g.mean() for g in groups])
    v = np.array([g.var(ddof=1) for g in groups])
    w = n / v
    mw = (w * m).sum() / w.sum()
    a = (w * (m - mw) ** 2).sum() / (k - 1)
    t = ((1 - w / w.sum()) ** 2 / (n - 1)).sum()
    return a / (1 + 2 * (k - 2) / (k ** 2 - 1) * t)


obs = 0


def say(text):
    global obs
    obs += 1
    print(f"\n{obs}. {text}")


say("Ra per group and stage (Tables S4/S5, 100 rows each): every group fills a band whose "
    "edges equal the uniform bounds of replay.py.")
for t in ("S4", "S5"):
    for ph in (1, 2, 3):
        ra = col(t, ph, RA)
        lo, hi = BOUNDS[(t, ph)]
        print(f"   {NAME[t]:8s} stage {ph}: min {ra.min():.2f} max {ra.max():.2f} "
              f"mean {ra.mean():.3f} SD {ra.std(ddof=1):.3f}; uniform bounds [{lo}, {hi}]; "
              f"values within 0.01 of the lower edge: {(ra <= lo + 0.01 + 1e-9).sum()}, "
              f"of the upper edge: {(ra >= hi - 0.01 - 1e-9).sum()}")

say("Row 5 of every group and stage equals the 'mean Ra value measured within the analyzed "
    "zone' of the representative tooth in the Figure 8 (sapphire) and Figure 9 (metallic) "
    "captions.")
for t in ("S4", "S5"):
    for ph in (1, 2, 3):
        r5 = col(t, ph, RA)[4]
        stored = col(t, ph, PRED)[4] + col(t, ph, DIFF)[4]
        print(f"   {NAME[t]:8s} stage {ph}: row 5 Ra = {r5:.2f}; caption {CAPTION[(t, ph)]:.2f}; "
              f"predicted + difference = {stored:.6f}")
print("   (predicted + difference gives the stored Ra; for row 5 it is the 2-decimal value "
      "itself, for the other rows a 3-decimal value: see 3.)")

say("The 'difference' column shows that Ra was stored with 3 decimals and printed with 2.")
def ndec(text):
    return len(text.split(".")[1]) if "." in text else 0


n_third = n_on3 = 0
for r in rows:
    stored = float(r[PRED]) + float(r[DIFF])
    tol = 0.5 * 10 ** -ndec(r[PRED]) + 0.5 * 10 ** -ndec(r[DIFF]) + 1e-12
    if abs(stored - float(r[RA])) > tol:          # stored value is not the printed 2-decimal one
        n_third += 1
        n_on3 += abs(stored - round(stored, 3)) <= tol
print(f"   In {n_third} of 600 rows predicted + difference differs from the printed 2-decimal Ra "
      f"by more than the printed precision of the two columns; in {n_on3} of these it equals a "
      f"3-decimal number within that precision.")
mism = sum(abs(float(r[RA]) - round(float(r[PRED]) + float(r[DIFF]), 3)) > 0.005 + 1e-9
           for r in rows)
print(f"   The printed Ra differs from that 3-decimal value by more than 0.005 in {mism} rows.")

say("The predicted column equals Equation (3) with the published coefficients, applied to an "
    "unrounded Ca/P ratio.")
for t in ("S4", "S5"):
    a, b, c, d, e = COEF[t]
    sub = [r for r in rows if r["table"] == t]
    x = np.array([float(r[CAP]) for r in sub])
    p = np.array([float(r[PSI]) for r in sub])
    pred = np.array([float(r[PRED]) for r in sub])
    f = a * x ** 2 + b * x + c * p ** 2 + d * p + e
    disc = np.maximum(b * b - 4 * a * (c * p ** 2 + d * p + e - pred), 0)
    roots = np.stack([(-b + np.sqrt(disc)) / (2 * a), (-b - np.sqrt(disc)) / (2 * a)])
    xi = roots[np.abs(roots - x).argmin(0), np.arange(len(x))]
    print(f"   {NAME[t]}: max |predicted - Eq.3(printed Ca/P)| = {np.abs(pred - f).max():.4f}; "
          f"Ca/P implied by the predicted value is within 0.005 of the printed Ca/P in "
          f"{(np.abs(xi - x) <= 0.005 + 1e-6).sum()} of {len(x)} rows")

say("R^2 of the regression, recomputed from the table (stored Ra = predicted + difference).")
paper_r2 = {"S4": "0.9954 / 0.995", "S5": "0.9823"}
for t in ("S4", "S5"):
    sub = [r for r in rows if r["table"] == t]
    pred = np.array([float(r[PRED]) for r in sub])
    diff = np.array([float(r[DIFF]) for r in sub])
    ra = pred + diff
    r2 = 1 - (diff ** 2).sum() / ((ra - ra.mean()) ** 2).sum()
    print(f"   {NAME[t]}: R^2 = {r2:.4f}; paper {paper_r2[t]}")

say("Ca/P ratio per stage (mean +- SD) against Section 3.4 of the paper.")
paper = {("S4", 1): "1.989 +- 0.155", ("S4", 2): "1.912 +- 0.102", ("S4", 3): "1.806 +- 0.105",
         ("S5", 1): "2.008 +- 0.153", ("S5", 2): "1.963 +- 0.107", ("S5", 3): "1.800 +- 0.054"}
for t in ("S4", "S5"):
    for ph in (1, 2, 3):
        x = col(t, ph, CAP)
        print(f"   {NAME[t]:8s} stage {ph}: {x.mean():.3f} +- {x.std(ddof=1):.3f} "
              f"(range {x.min():.2f}-{x.max():.2f}); paper {paper[(t, ph)]}")

say("Kolmogorov-Smirnov normality test of Ra (normal with the sample mean and SD) and Welch "
    "ANOVA across the three stages, against Section 3.3 of the paper.")
for t in ("S4", "S5"):
    groups = []
    for ph in (1, 2, 3):
        ra = col(t, ph, RA)
        groups.append(ra)
        dks, pks = stats.kstest(ra, "norm", args=(ra.mean(), ra.std(ddof=1)))
        print(f"   {NAME[t]:8s} stage {ph}: KS D = {dks:.4f}, p = {pks:.3f}")
    print(f"   {NAME[t]}: Welch ANOVA F = {welch_anova(groups):.1f}; paper F = "
          f"{'4127.53' if t == 'S4' else '5874.22'}")
print("   Paper: stage 2 (after bracket removal) 'did not meet the normality criterion "
      "(p < 0.01)' for both bracket types; stages 1 and 3 'showed a normal distribution'.")

say("The stage 3 values quoted in Section 3.2 ('metallic group ... (1.73 um) compared to the "
    "sapphire group (2.11 um)') against the table means.")
for t in ("S5", "S4"):
    ra = col(t, 3, RA)
    print(f"   {NAME[t]}: table stage 3 mean {ra.mean():.3f}, row 5 {ra[4]:.2f}")

fc = HERE / "figure_comparison.csv"
if fc.exists():
    say("Figure 10 (raster) read at each tooth's x position, compared with the table "
        "(from figure_comparison.csv, written by make_overlays.py).")
    tot_read = tot_agree = 0
    for r in csv.DictReader(open(fc, encoding="utf-8")):
        ag = int(r["agree_reproduced"]) + int(r["agree_other"])
        tot_read += int(r["vertices_read"])
        tot_agree += ag
        print(f"   {r['series']}: {r['vertices_read']} of 100 vertices read, {ag} within "
              f"+-{r['tolerance_um']} um of the table value (median |diff| "
              f"{r['median_abs_diff_um']} um)")
    print(f"   total: {tot_agree} of {tot_read} read vertices agree with the table")
