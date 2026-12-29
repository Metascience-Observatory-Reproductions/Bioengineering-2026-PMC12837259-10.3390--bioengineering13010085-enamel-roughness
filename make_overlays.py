"""Draw the Ra values of supplementary Tables S4/S5 on the published Figure 10 and count how
many plotted line vertices agree with them.

Figure 10 is a raster line chart (one line per bracket group and stage, x = tooth 1-100,
y = Ra in um). The script takes the embedded image from the article PDF in sources/, reads
each line's height at every tooth's x position (by colour, from the figure's own legend
colours) and compares it with the table's value for that tooth.

Axis calibration comes only from the figure itself (pixel positions in the embedded image,
3099 x 500 px):
  y: the horizontal gridlines labelled 4.00 (row 38.5) and 0.00 (row 468.5);
  x: the centres of the category labels "1" (column 156) and "100" (column 2592).
Accuracy of the reading: about +-0.01 um (1 px = 0.0093 um); lines are ~4 px thick.

Writes overlays/figure_10_overlay.png, figure_comparison.csv and figure10_read_values.csv.
Needs sources/10.3390--bioengineering13010085.pdf (not committed) and compare.csv.
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--bioengineering13010085.pdf"
FIG_PAGE = 16          # 0-based page index of Figure 10
FIG_XREF_WIDTH = 3099  # the embedded chart image is 3099 x 500 px

# calibration (pixel positions in the embedded image)
Y_TICK_HI, Y_PX_HI = 4.00, 38.5     # gridline labelled 4.00
Y_TICK_LO, Y_PX_LO = 0.00, 468.5    # gridline labelled 0.00
X_TICK_A, X_PX_A = 1, 156.0         # category label "1"
X_TICK_B, X_PX_B = 100, 2592.0      # category label "100"
TOL = 0.03                           # agreement tolerance, um (about 3 px)

# legend colours (sampled from the legend swatches) and series order in the figure legend
SERIES = [
    ("S4", 1, "Ra initial - sapphire", (25, 125, 190)),
    ("S4", 2, "Ra after debracketing - sapphire", (220, 72, 70)),
    ("S4", 3, "Ra after remineralization - sapphire", (142, 187, 76)),
    ("S5", 1, "Ra initial - metallic", (136, 97, 163)),
    ("S5", 2, "Ra after debracketing - metallic", (2, 174, 199)),
    ("S5", 3, "Ra after remineralization - metallic", (254, 150, 62)),
]
BACKGROUND = [(255, 255, 255), (217, 217, 217), (89, 89, 89), (0, 0, 0)]


def y_to_px(v):
    return Y_PX_LO + (v - Y_TICK_LO) * (Y_PX_HI - Y_PX_LO) / (Y_TICK_HI - Y_TICK_LO)


def px_to_y(p):
    return Y_TICK_LO + (p - Y_PX_LO) * (Y_TICK_HI - Y_TICK_LO) / (Y_PX_HI - Y_PX_LO)


def x_to_px(i):
    return X_PX_A + (i - X_TICK_A) * (X_PX_B - X_PX_A) / (X_TICK_B - X_TICK_A)


def load_figure():
    doc = fitz.open(PDF)
    page = doc[FIG_PAGE]
    for info in page.get_images(full=True):
        pix = fitz.Pixmap(doc, info[0])
        if pix.width == FIG_XREF_WIDTH and pix.height == 500:
            if pix.n != 3:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
    raise SystemExit("Figure 10 image not found in the PDF")


def classify(img):
    """Label each pixel with the nearest palette colour (series 0-5, or background)."""
    pal = np.array([c for *_, c in SERIES] + BACKGROUND, float)
    d = ((img[:, :, None, :].astype(float) - pal[None, None]) ** 2).sum(-1)
    lab = d.argmin(-1)
    lab[d.min(-1) > 60 ** 2] = -1
    return lab


def read_series(lab, s):
    """Height (um) of series s at each tooth's x position, or nan where it is not visible."""
    out = []
    for i in range(1, 101):
        x = int(round(x_to_px(i)))
        rows = np.where((lab[25:475, x - 1:x + 2] == s).any(1))[0] + 25
        if len(rows) == 0:
            out.append(np.nan)
            continue
        runs = np.split(rows, np.where(np.diff(rows) > 2)[0] + 1)
        run = max(runs, key=len)
        out.append(px_to_y((run[0] + run[-1]) / 2))
    return np.array(out)


def main():
    img = load_figure()
    lab = classify(img)
    cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    per_point, summary = [], []
    for s, (table, stage, name, colour) in enumerate(SERIES):
        rows = [r for r in cmp_rows if r["table"] == table and int(r["stage"]) == stage]
        pub = np.array([float(r["Ra_published"]) for r in rows])
        gen = np.array([float(r["Ra_generated"]) for r in rows])
        claimed = np.array([r["claimed"] == "1" for r in rows])
        read = read_series(lab, s)
        seen = ~np.isnan(read)
        agree = seen & (np.abs(read - pub) <= TOL)
        for i in range(100):
            per_point.append({"table": table, "stage": stage, "tooth": i + 1,
                              "Ra_published": rows[i]["Ra_published"],
                              "claimed": int(claimed[i]),
                              "figure_read": "" if not seen[i] else f"{read[i]:.3f}",
                              "agrees_within_tol": "" if not seen[i] else int(agree[i])})
        summary.append({
            "series": name, "table": table, "stage": stage, "file_values": 100,
            "vertices_read": int(seen.sum()),
            "agree_reproduced": int((agree & claimed).sum()),
            "reproduced_read": int((seen & claimed).sum()),
            "agree_other": int((agree & ~claimed).sum()),
            "other_read": int((seen & ~claimed).sum()),
            "median_abs_diff_um": round(float(np.nanmedian(np.abs(read - pub))), 4),
            "tolerance_um": TOL,
        })
        SERIES_DATA.append((name, pub, gen, claimed, read))
    with open(HERE / "figure_comparison.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    with open(HERE / "figure10_read_values.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_point[0]))
        w.writeheader()
        w.writerows(per_point)

    n_agree = sum(r["agree_reproduced"] + r["agree_other"] for r in summary)
    n_read = sum(r["vertices_read"] for r in summary)

    # ---- figure: published (top) and with the table values drawn on (bottom)
    h, w_ = img.shape[:2]
    dpi = 100
    fig, axes = plt.subplots(2, 1, figsize=(w_ / dpi, 2 * h / dpi + 2.4), dpi=dpi)
    fig.subplots_adjust(left=0.005, right=0.995, top=0.95, bottom=0.08, hspace=0.18)
    for ax in axes:
        ax.imshow(img)
        ax.set_xlim(0, w_)
        ax.set_ylim(h, 0)
        ax.axis("off")
    axes[0].set_title("Figure 10 as published", fontsize=22, loc="left")
    ax = axes[1]
    xs = np.array([x_to_px(i) for i in range(1, 101)])
    for name, pub, gen, claimed, read in SERIES_DATA:
        ax.scatter(xs[claimed], y_to_px(pub[claimed]), s=40, marker="o", facecolors="none",
                   edgecolors="#c00000", linewidths=1.6, zorder=3)
        ax.scatter(xs[~claimed], y_to_px(pub[~claimed]), s=160, marker="o", facecolors="none",
                   edgecolors="#0033cc", linewidths=2.5, zorder=4)
    ax.scatter([], [], s=40, marker="o", facecolors="none", edgecolors="#c00000",
               label="Table S4/S5 Ra value reproduced by NumPy seed 42 (595)")
    ax.scatter([], [], s=160, marker="o", facecolors="none", edgecolors="#0033cc",
               label="Table S4/S5 Ra value not reproduced (row 5, 5 cells)")
    fig.legend(loc="lower left", bbox_to_anchor=(0.03, 0.0), ncol=2, fontsize=18, frameon=False)
    ax.set_title(f"Fig. 10: {n_agree} of {n_read} plotted line vertices read off the image equal "
                 f"a Table S4/S5 Ra value (within ±{TOL} µm); table values drawn on top",
                 fontsize=22, loc="left")
    (HERE / "overlays").mkdir(exist_ok=True)
    out_png = HERE / "overlays" / "figure_10_overlay.png"
    fig.savefig(out_png, dpi=dpi)
    from PIL import Image  # installed with matplotlib; palette PNG keeps the file under 1 MB
    Image.open(out_png).convert("RGB").quantize(colors=128).save(out_png, optimize=True)
    print(f"Figure 10: {n_agree} of {n_read} line vertices read agree with the table "
          f"(+-{TOL} um); 600 table values")
    for r in summary:
        print(f"  {r['series']}: read {r['vertices_read']}/100, agree "
              f"{r['agree_reproduced']}/{r['reproduced_read']} reproduced + "
              f"{r['agree_other']}/{r['other_read']} other; median |diff| "
              f"{r['median_abs_diff_um']} um")


SERIES_DATA = []
if __name__ == "__main__":
    main()
