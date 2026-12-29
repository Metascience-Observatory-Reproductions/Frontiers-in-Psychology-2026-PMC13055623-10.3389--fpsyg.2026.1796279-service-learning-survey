"""Compare Figures 1 and 2 of the article with the supplementary dataset.

Figure 1 (bar chart, raster image on PDF page 6): the sense-of-community score (mean of Q14-Q21)
of small teams (Q6_TeamSize codes 1-2, "2-10 members") and large teams (codes 3-4), mean +/- SEM,
recomputed from Dataset_Cleaned_N735.csv and drawn on the published bars in the figure's own
y-axis units. Every cell of the file is reproduced by replay.py (compare.csv), so all file
markers are red.

Figure 2 (correlation heat map, raster image on PDF page 8): cannot take an overlay, so it is
replotted from the file (Pearson r between the four scale scores) with the same layout and the
colour scale taken from the colours of the published cells.

Writes overlays/figure_1_overlay.png, overlays/figure_2_overlay.png and figure_comparison.csv.
Needs PyMuPDF, NumPy and matplotlib, and the article PDF in sources/ (not redistributed).
"""
import csv
from pathlib import Path

import matplotlib
import numpy as np
import pymupdf

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3389--fpsyg.2026.1796279.pdf"
OUT = HERE / "overlays"
CREDIT = "Xiao 2026 (CC BY 4.0)"
GEN = "NumPy RandomState(42)"

# ---- Figure 1: calibration from the figure's own y-axis tick labels (image pixels) -----------
# The axis has tick labels 3.0, 3.2, ..., 4.2 and no tick marks; the labels are 126 px apart.
# Calibration uses the vertical centres of the outermost labels:
Y_PIX_3_0 = 812.5   # centre of the "3.0" label (the x-axis line is at 817.5)
Y_PIX_4_2 = 56.5    # centre of the "4.2" label
# Published marks read off the image (pixel rows): bar tops and error-bar caps.
BARS = [  # (label, x centre px, bar top px, upper cap px, lower cap px, team codes)
    ("small teams (2-10 members)", 559, 256.5, 235.5, 277.0, (1, 2)),
    ("large teams (11+ members)", 1058, 522.0, 491.5, 550.5, (3, 4)),
]
PRINTED = {"small teams (2-10 members)": ("3.89", 441), "large teams (11+ members)": ("3.47", 294)}


def y_value(px):
    return 3.0 + (Y_PIX_3_0 - px) * (4.2 - 3.0) / (Y_PIX_3_0 - Y_PIX_4_2)


def y_pixel(v):
    return Y_PIX_3_0 - (v - 3.0) * (Y_PIX_3_0 - Y_PIX_4_2) / (4.2 - 3.0)


def page_image(page_no):
    """The single raster image on a PDF page (0-based page number), as an RGB array."""
    doc = pymupdf.open(PDF)
    xref = max(doc[page_no].get_images(full=True), key=lambda im: im[2] * im[3])[0]
    pix = pymupdf.Pixmap(doc, xref)
    if pix.n != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)


rows = list(csv.DictReader(open(HERE / "Dataset_Cleaned_N735.csv", encoding="utf-8")))
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
cols = [c for c in rows[0] if c != "sheet_row"]


def as_written(c, g):
    """The value replay.py's generated number becomes in the sheet."""
    g = float(g)
    return int(g) if int(c[1:].split("_")[0]) <= 7 else int(min(5, max(1, np.round(g))))


reproduced = {c: sum(int(r[f"{c}_published"]) == as_written(c, r[f"{c}_generated"]) for r in cmp_rows)
              for c in cols}
assert all(v == len(rows) for v in reproduced.values()), "compare.csv: not every cell reproduced"
D = {c: np.array([int(r[c]) for r in rows]) for c in cols}
SCORE = {k: np.column_stack([D[c] for c in cols if c.endswith("_" + k)]).mean(1)
         for k in ("SLQ", "SOC", "PSB", "SR")}
OUT.mkdir(exist_ok=True)
comparison = []

# ---- Figure 1 ----------------------------------------------------------------------------
img = page_image(5)
h, w, _ = img.shape
fig, axes = plt.subplots(1, 2, figsize=(2 * w / 150, h / 150 + 0.9), dpi=150)
for ax in axes:
    ax.imshow(img)
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
axes[0].set_title("Figure 1 as published", fontsize=11)
ax = axes[1]
worst = 0.0
for label, x, top, cap_hi, cap_lo, codes in BARS:
    v = SCORE["SOC"][np.isin(D["Q6_TeamSize"], codes)]
    m, se = v.mean(), v.std(ddof=1) / np.sqrt(len(v))
    pub_m = y_value(top)
    pub_se = (y_value(cap_hi) - y_value(cap_lo)) / 2
    worst = max(worst, abs(pub_m - m))
    ax.plot([x - 150, x + 150], [y_pixel(m)] * 2, color="red", lw=2.5)
    ax.plot(x, y_pixel(m), "o", mfc="none", mec="red", ms=11, mew=2.5)
    ax.plot([x, x], [y_pixel(m - se), y_pixel(m + se)], color="red", lw=2)
    for yy in (m - se, m + se):
        ax.plot([x - 30, x + 30], [y_pixel(yy)] * 2, color="red", lw=2)
    ax.text(x + 160, y_pixel(m), f"file: {m:.2f} +/- {se:.3f}\n(n = {len(v)})", color="red",
            fontsize=9, va="center", ha="left",
            bbox=dict(fc="white", ec="red", alpha=0.85, boxstyle="round,pad=0.2"))
    printed, n_printed = PRINTED[label]
    comparison += [
        dict(figure="Figure 1", element=f"{label} mean", figure_value=f"{pub_m:.2f}",
             file_value=f"{m:.2f}", difference=f"{pub_m - m:+.2f}",
             readout=f"bar top read off the image, +/-0.01; label printed {printed}"),
        dict(figure="Figure 1", element=f"{label} SEM", figure_value=f"{pub_se:.3f}",
             file_value=f"{se:.3f}", difference=f"{pub_se - se:+.3f}",
             readout="half the error bar read off the image, +/-0.005"),
        dict(figure="Figure 1", element=f"{label} n", figure_value=str(n_printed),
             file_value=str(len(v)), difference=f"{n_printed - len(v):+d}", readout="printed under the bar"),
    ]
ax.plot([], [], "o", mfc="none", mec="red", ms=9, mew=2,
        label=f"file mean +/- SEM (Q14-Q21), all cells reproduced by {GEN}")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.0), fontsize=9, framealpha=0.95)
ax.set_title("Figure 1 with the Dataset_Cleaned_N735 means drawn on top "
             f"(largest bar difference {worst:.2f})", fontsize=11)
fig.tight_layout()
fig.savefig(OUT / "figure_1_overlay.png", dpi=110)
plt.close(fig)

# ---- Figure 2 ----------------------------------------------------------------------------
img = page_image(7)
h, w, _ = img.shape
FIG2 = [[1.000, 0.582, 0.493, 0.511], [0.582, 1.000, 0.615, 0.598],
        [0.493, 0.615, 1.000, 0.672], [0.511, 0.598, 0.672, 1.000]]   # printed in the figure
# The figure's colour bar is drawn with a horizontal shading, so the colour scale is taken from
# the cells themselves: the fill colour of each published cell (sampled 90 px right of and below
# the cell centre, clear of the printed number and the dashed diagonal) against its printed value.
CELL_X = [551, 850, 1151, 1451]   # cell centres, image pixels
CELL_Y = [266, 567, 868, 1169]
anchors = sorted({(FIG2[i][j], tuple(img[CELL_Y[i] + 90, CELL_X[j] + 90] / 255.0))
                  for i in range(4) for j in range(4)})
grid = np.linspace(0.40, 1.00, 256)
cmap = ListedColormap(np.column_stack([np.interp(grid, [v for v, _ in anchors], [c[k] for _, c in anchors])
                                       for k in range(3)]))
names = ["SLQ", "SOC", "PSB", "SR"]
labels = ["Service-Learning\nQuality", "Sense of\nCommunity", "Prosocial\nBehavior", "Social\nResponsibility"]
R = np.corrcoef(np.array([SCORE[k] for k in names]))
fig, axes = plt.subplots(1, 2, figsize=(15, 5.6), dpi=110, gridspec_kw=dict(width_ratios=[1.35, 1]))
axes[0].imshow(img)
axes[0].axis("off")
axes[0].set_title("Figure 2 as published", fontsize=11)
ax = axes[1]
im = ax.imshow(R, cmap=cmap, vmin=0.40, vmax=1.00)
for i in range(4):
    for j in range(4):
        ax.text(j, i, f"{R[i, j]:.3f}", ha="center", va="center", fontsize=12, fontweight="bold",
                color="white" if R[i, j] > 0.75 else "#333333")
        if i < j:
            comparison.append(dict(figure="Figure 2", element=f"r {names[i]}-{names[j]}",
                                   figure_value=f"{FIG2[i][j]:.3f}", file_value=f"{R[i, j]:.3f}",
                                   difference=f"{FIG2[i][j] - R[i, j]:+.3f}", readout="printed in the cell"))
ax.set_xticks(range(4), labels, fontsize=9)
ax.set_yticks(range(4), labels, fontsize=9)
ax.xaxis.tick_top()
cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, ticks=[0.40, 0.55, 0.70, 0.85, 1.00])
cb.set_label("Correlation (colours from the published cells;\nvalues below 0.493 in the 0.493 colour)")
ax.set_title("replotted from Dataset_Cleaned_N735 (Pearson r of scale means);\n"
             f"off-diagonal r {R[np.triu_indices(4, 1)].min():.3f}-{R[np.triu_indices(4, 1)].max():.3f} "
             f"vs {min(FIG2[i][j] for i in range(4) for j in range(4) if i < j):.3f}-"
             f"{max(FIG2[i][j] for i in range(4) for j in range(4) if i < j):.3f} in the figure",
             fontsize=11)
fig.tight_layout()
fig.savefig(OUT / "figure_2_overlay.png", dpi=110)
plt.close(fig)

with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, list(comparison[0]))
    wr.writeheader()
    wr.writerows(comparison)
for r in comparison:
    print(f"{r['figure']} {r['element']}: figure {r['figure_value']}, file {r['file_value']} ({r['difference']})")
