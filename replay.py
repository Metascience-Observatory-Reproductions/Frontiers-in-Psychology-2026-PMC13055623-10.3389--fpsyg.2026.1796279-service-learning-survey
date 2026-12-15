"""Regenerate the supplementary dataset Dataset_Cleaned_N735.xlsx with NumPy and compare every cell.

The whole sheet (735 rows x 33 columns) is one pass of NumPy's legacy generator seeded with 42:
  - Q1, Q2, Q3, Q5, Q6, Q7: np.random.choice(codes, 735, p=...), one uniform draw per row;
  - Q4_Participation: the constant 1 (no draw);
  - Q8-Q33: four Likert scales. One normal "general" factor per respondent, then for each scale
    a (735, k+1) block of normal draws: column 0 is the scale's own factor, columns 1..k are the
    item noises. Item = clip(round(mean + a*general + 0.5*scale factor + c*noise
    + s*small_team), 1, 5), with small_team = 1 for team-size codes 1-2.

Reads Dataset_Cleaned_N735.csv (the transcription), writes compare.csv with one
published / generated / diff triplet per column, and exits non-zero on any mismatch.
For the Likert items `generated` is the unrounded value before round() and clip().
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 735

# ---- generate, in stream order ------------------------------------------------------------
rs = np.random.RandomState(42)                       # = np.random.seed(42)
gen = {}                                             # column -> generated values (exact)
out = {}                                             # column -> values as written to the sheet

gen["Q1_Gender"] = rs.choice([1, 2], N, p=[0.4, 0.6])
gen["Q2_Grade"] = rs.choice([1, 2, 3, 4, 5], N, p=[0.35, 0.35, 0.2, 0.08, 0.02])
gen["Q3_Major"] = rs.choice([1, 2, 3, 4], N, p=[0.4, 0.4, 0.1, 0.1])
gen["Q4_Participation"] = np.ones(N, dtype=int)      # constant, draws nothing
gen["Q5_Duration"] = rs.choice([1, 2, 3, 4], N, p=[0.3, 0.4, 0.2, 0.1])
gen["Q6_TeamSize"] = rs.choice([1, 2, 3, 4], N, p=[0.25, 0.35, 0.25, 0.15])
gen["Q7_Target"] = rs.choice([1, 2, 3, 4, 5, 6, 7], N, p=[0.25, 0.15, 0.05, 0.2, 0.15, 0.15, 0.05])
for c in list(gen):
    out[c] = gen[c]

general = rs.normal(0, 1, N)                         # first normal draws, after the 4410 uniform draws above
small = (gen["Q6_TeamSize"] <= 2).astype(float)      # "small team" = 2-10 members

# scale: (first item, number of items, mean, a (general), c (item noise), s (small team))
SCALES = [("SLQ", 8, 6, 3.6, 0.3, 0.95, 0.0),
          ("SOC", 14, 8, 3.67, 0.3, 0.9, 0.12),
          ("PSB", 22, 6, 3.988, 0.36, 0.85, 0.048),
          ("SR", 28, 6, 4.085, 0.36, 0.85, 0.06)]
for name, first, k, mean, a, c, s in SCALES:
    z = rs.normal(0, 1, (N, k + 1))
    for j in range(k):
        col = f"Q{first + j}_{name}"
        v = mean + a * general + 0.5 * z[:, 0] + c * z[:, j + 1] + s * small
        gen[col] = v
        out[col] = np.clip(np.round(v), 1, 5).astype(int)

# ---- compare with the transcription ------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "Dataset_Cleaned_N735.csv", encoding="utf-8")))
cols = [c for c in rows[0] if c != "sheet_row"]
assert len(rows) == N and cols == list(gen), "column order or row count differs"

per_col, bad = {}, []
table = []
for i, r in enumerate(rows):
    line = {"sheet_row": r["sheet_row"]}
    for c in cols:
        pub = int(r[c])
        g = gen[c][i]
        g = int(g) if c in ("Q1_Gender", "Q2_Grade", "Q3_Major", "Q4_Participation", "Q5_Duration",
                            "Q6_TeamSize", "Q7_Target") else float(g)
        d = pub - g
        line[f"{c}_published"] = pub
        line[f"{c}_generated"] = repr(g)
        line[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
        ok = pub == int(out[c][i])
        per_col[c] = per_col.get(c, 0) + ok
        if not ok:
            bad.append((r["sheet_row"], c, pub, out[c][i]))
    table.append(line)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(table[0]))
    w.writeheader()
    w.writerows(table)

print("Dataset_Cleaned_N735.xlsx, 735 rows; NumPy RandomState(42)")
print("  demographic codes (np.random.choice):")
for c in cols[:7]:
    print(f"    {c:17s} {per_col[c]} of {N}" + ("   (constant 1, no draw)" if c == "Q4_Participation" else ""))
for name, first, k, *_ in SCALES:
    group = [f"Q{first + j}_{name}" for j in range(k)]
    print(f"  {name} items Q{first}-Q{first + k - 1}: {sum(per_col[c] for c in group)} of {N * k}")
for b in bad[:20]:
    print("  MISMATCH sheet row {}, {}: published {}, generated {}".format(*b))
total = sum(per_col.values())
print(f"\n{total} of {N * len(cols)} cells reproduced "
      f"({total - per_col['Q4_Participation']} from the seed-42 stream, 735 constant).")
sys.exit(0 if not bad else 1)
