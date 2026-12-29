"""Compare Figure 1D of Guo et al. 2024 (waterfall of PSA change from baseline, %) with the change
computed from the supplementary tables: 100 * (Post-Treatment PSA - Baseline PSA) / Baseline PSA.

Figure 1 is a raster image in the article PDF (page 4). This script reads that image from
sources/10.3389--fgene.2024.1505163.pdf, calibrates panel D from its own tick marks, measures the
height and colour of each of the 41 bars, pairs them with the table values cohort by cohort (both
sorted, as a waterfall is), writes figure_comparison.csv and overlays/figure_1D_overlay.png.

Run after replay.py.  python make_overlays.py [--check-calibration]
"""

import csv
import io
import sys
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3389--fgene.2024.1505163.pdf"
PAGE = 3                      # 0-based: the page holding Figure 1

# ---- calibration, in pixels of the embedded 1968 x 2039 image of Figure 1 -------------------
# y: centres of the tick marks labelled 100 and -100 on panel D's y axis (left of the axis line)
Y_TICK_100 = 1582.0
Y_TICK_M100 = 1858.5
# x: centres of the tick marks labelled 1 and 41 on panel D's x axis ("Patient")
X_TICK_1 = 139.5
X_TICK_41 = 792.5
Y_ZERO_LINE = 1720            # the zero line, drawn across the panel
OUTLINE_INSET = 0.5           # a bar's outline is 2 px wide and counted as coloured: its centre (the bar's
                              # end) lies 0.5 px inside the outermost coloured pixel
CROP = (0, 1468, 955, 2039)   # panel D: left, top, right, bottom
TOL = 1.5                     # comparison tolerance, % (about 2 px)


def to_value(y):
    return 100 + (y - Y_TICK_100) * (-200.0) / (Y_TICK_M100 - Y_TICK_100)


def to_pixel(v):
    return Y_TICK_100 + (v - 100) * (Y_TICK_M100 - Y_TICK_100) / (-200.0)


def bar_x(k):                 # k = 1..41
    return X_TICK_1 + (k - 1) * (X_TICK_41 - X_TICK_1) / 40


def load_image():
    doc = fitz.open(PDF)
    xref = doc[PAGE].get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    return np.asarray(Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB"))


def measure(img):
    a = img.astype(int)
    bars = []
    for k in range(1, 42):
        x = int(round(bar_x(k)))
        col = a[:, x - 2:x + 3].mean(axis=1)
        coloured = (col.max(axis=1) - col.min(axis=1)) > 40
        if coloured[Y_ZERO_LINE - 4]:            # bar above zero
            y = Y_ZERO_LINE - 4
            while coloured[y - 1]:
                y -= 1
            edge, rgb = y + OUTLINE_INSET, col[Y_ZERO_LINE - 4]
        else:                                    # bar below zero
            y = Y_ZERO_LINE + 4
            while coloured[y + 1]:
                y += 1
            edge, rgb = y - OUTLINE_INSET, col[Y_ZERO_LINE + 4]
        cohort = "A" if rgb[2] > rgb[1] else "B"   # Cohort A bars are blue, Cohort B green
        bars.append({"bar": k, "cohort": cohort, "edge_px": edge, "value": to_value(edge)})
    return bars


def table_changes():
    base = list(csv.DictReader(open(HERE / "supplemental_table_2_baseline.csv", encoding="utf-8")))
    resp = list(csv.DictReader(open(HERE / "supplemental_table_1_response.csv", encoding="utf-8")))
    out = []
    for b, r in zip(base, resp):
        assert b["Patient ID"] == r["Patient ID"]
        pre = float(b["Baseline PSA"])
        post_text = r["Post-Treatment PSA (ng/ml)"]
        post = 0.0 if post_text == "Undetectable" else float(post_text)
        change = 100 * (post - pre) / pre if pre > 0 else None
        out.append({"patient": b["Patient ID"], "cohort": b["Cohort"], "baseline": b["Baseline PSA"],
                    "post": post_text, "change": change})
    return out


def pair(bars, rows):
    """Within each cohort pair the bars and the table changes in descending order. A cohort with
    one bar more than finite table values leaves out the bar whose removal gives the smallest
    largest difference."""
    pairs, unpaired_bars, unpaired_rows = [], [], []
    for c in "AB":
        cb = sorted([b for b in bars if b["cohort"] == c], key=lambda b: -b["value"])
        cr = sorted([r for r in rows if r["cohort"] == c and r["change"] is not None], key=lambda r: -r["change"])
        unpaired_rows += [r for r in rows if r["cohort"] == c and r["change"] is None]
        extra = len(cb) - len(cr)
        if extra == 1:
            best = min(range(len(cb)), key=lambda j: max(abs(b["value"] - r["change"]) for b, r in
                                                         zip(cb[:j] + cb[j + 1:], cr)))
            unpaired_bars.append(cb[best])
            cb = cb[:best] + cb[best + 1:]
        assert len(cb) == len(cr), (c, len(cb), len(cr))
        pairs += list(zip(cb, cr))
    return pairs, unpaired_bars, unpaired_rows


def main():
    img = load_image()
    bars = measure(img)
    rows = table_changes()
    pairs, extra_bars, no_value = pair(bars, rows)
    within = sum(abs(b["value"] - r["change"]) <= TOL for b, r in pairs)
    maxd = max(abs(b["value"] - r["change"]) for b, r in pairs)

    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["panel", "cohort", "bars_in_figure", "finite_table_values", "pairs_within_tol",
                    "tolerance_pct", "largest_abs_diff_pct", "bars_without_table_value",
                    "table_rows_without_finite_change"])
        for c in "AB":
            pc = [(b, r) for b, r in pairs if b["cohort"] == c]
            w.writerow(["1D", c, sum(b["cohort"] == c for b in bars),
                        sum(r["cohort"] == c and r["change"] is not None for r in rows),
                        sum(abs(b["value"] - r["change"]) <= TOL for b, r in pc), TOL,
                        f'{max(abs(b["value"] - r["change"]) for b, r in pc):.1f}',
                        "; ".join(f'bar {b["bar"]} ({b["value"]:.0f}%)' for b in extra_bars if b["cohort"] == c),
                        "; ".join(f'patient {r["patient"]} (baseline {r["baseline"]}, post {r["post"]})'
                                  for r in no_value if r["cohort"] == c)])
    with open(HERE / "figure_1D_bars.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["bar", "bar_cohort", "bar_value_pct", "patient", "baseline_psa", "post_psa", "table_change_pct", "diff_pct"])
        paired = {b["bar"]: r for b, r in pairs}
        for b in bars:
            r = paired.get(b["bar"])
            w.writerow([b["bar"], b["cohort"], f'{b["value"]:.1f}'] +
                       ([r["patient"], r["baseline"], r["post"], f'{r["change"]:.1f}',
                         f'{b["value"] - r["change"]:.1f}'] if r else ["", "", "", "", ""]))

    # ---- overlay ------------------------------------------------------------------------
    l, t, rgt, btm = CROP
    crop = img[t:btm, l:rgt]
    fig, axes = plt.subplots(1, 2, figsize=(2 * (rgt - l) / 100, (btm - t) / 100 + 0.6), dpi=100)
    for ax in axes:
        ax.imshow(crop, extent=(l, rgt, btm, t))
        ax.set_xlim(l, rgt)
        ax.set_ylim(btm, t)
        ax.axis("off")
    axes[0].set_title("Fig. 1D as published", fontsize=11)
    ax = axes[1]
    half = 0.42 * (X_TICK_41 - X_TICK_1) / 40
    if "--check-calibration" in sys.argv:
        for v in (150, 100, 50, 0, -50, -100, -150):
            ax.plot([X_TICK_1 - 30, X_TICK_1 - 10], [to_pixel(v)] * 2, color="magenta", lw=1)
        for k in (1, 6, 11, 16, 21, 26, 31, 36, 41):
            ax.plot([bar_x(k)] * 2, [to_pixel(-150) + 8, to_pixel(-150) + 20], color="magenta", lw=1)
    for b, r in pairs:
        x = bar_x(b["bar"])
        ax.plot([x - half, x + half], [to_pixel(r["change"])] * 2, color="red", lw=2.4, solid_capstyle="butt")
    for b in extra_bars:
        x = bar_x(b["bar"])
        ax.plot(x, b["edge_px"], marker="o", ms=14, mfc="none", mec="0.35", mew=1.4)
        ax.annotate("no finite table value (patient 25: baseline PSA 0)", (x, b["edge_px"]),
                    xytext=(x - 380, Y_ZERO_LINE - 18), fontsize=9, color="0.2",
                    arrowprops=dict(arrowstyle="-", color="0.35", lw=0.8))
    ax.plot([], [], color="red", lw=2.4, label="100 x (post - baseline) / baseline from the supplementary\n"
            "tables (all 41 baseline PSA values reproduced by the generator)")
    ax.plot([], [], marker="o", ms=9, mfc="none", mec="0.35", ls="none", label="bar with no table value")
    ax.legend(loc="upper left", bbox_to_anchor=(0.20, 0.76), fontsize=8, frameon=True)
    ax.set_title(f"Fig. 1D: {within} of {len(pairs)} bars equal the table's change (±{TOL}%); "
                 f"largest difference {maxd:.1f}%", fontsize=10)
    fig.tight_layout()
    (HERE / "overlays").mkdir(exist_ok=True)
    fig.savefig(HERE / "overlays" / "figure_1D_overlay.png", dpi=100)
    print(f"Fig. 1D: {len(bars)} bars; {within} of {len(pairs)} paired bars within ±{TOL}% of the table's change "
          f"(largest difference {maxd:.1f}%); bars without a table value: "
          + ", ".join(f'bar {b["bar"]} (Cohort {b["cohort"]}, {b["value"]:.0f}%)' for b in extra_bars)
          + "; table rows without a finite change: "
          + ", ".join(f'patient {r["patient"]}' for r in no_value))


if __name__ == "__main__":
    main()
