"""Consistency checks on Dataset_Cleaned_N735.csv that need no rngdetect.

1-2 look at the generator fit (how tightly the recipe in replay.py is pinned down);
3-11 recompute the statistics the article reports from the published file;
12 prints the Figure 1 / Figure 2 comparison written by make_overlays.py.
Needs NumPy and SciPy.
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "Dataset_Cleaned_N735.csv", encoding="utf-8")))
COLS = [c for c in rows[0] if c != "sheet_row"]
D = {c: np.array([int(r[c]) for r in rows]) for c in COLS}
N = len(rows)
SCALE = {k: np.column_stack([D[c] for c in COLS if c.endswith("_" + k)]) for k in ("SLQ", "SOC", "PSB", "SR")}
SCORE = {k: v.mean(1) for k, v in SCALE.items()}
n_obs = 0


def obs(title):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {title}")


# -------------------------------------------------------------------------------------------
obs("Demographic codes are fixed intervals of the aligned uniform draw (np.random.choice)")
CHOICE = [("Q1_Gender", [0.4, 0.6]), ("Q2_Grade", [0.35, 0.35, 0.2, 0.08, 0.02]),
          ("Q3_Major", [0.4, 0.4, 0.1, 0.1]), ("Q5_Duration", [0.3, 0.4, 0.2, 0.1]),
          ("Q6_TeamSize", [0.25, 0.35, 0.25, 0.15]),
          ("Q7_Target", [0.25, 0.15, 0.05, 0.2, 0.15, 0.15, 0.05])]
u = np.random.RandomState(42).random_sample(6 * N + 2)
for j, (c, p) in enumerate(CHOICE):
    v = D[c]
    bounds = np.cumsum(p)
    viol = {}
    for shift in (-1, 0, 1):
        start = j * N + shift
        if start < 0:
            continue
        uu = u[start:start + N]
        order = np.argsort(uu)
        viol[shift] = int((np.diff(v[order]) < 0).sum())
    uu = u[j * N:(j + 1) * N]
    spans = ", ".join(f"{k}: {uu[v == k].min():.4f}-{uu[v == k].max():.4f}" for k in sorted(set(v)))
    print(f"   {c} (draws {j * N}-{(j + 1) * N - 1}; cumulative p {', '.join(f'{b:g}' for b in bounds)})")
    print(f"      u range per code  {spans}")
    print(f"      order violations: aligned {viol[0]}, one draw earlier {viol.get(-1, '-')}, "
          f"one draw later {viol[1]}")

# -------------------------------------------------------------------------------------------
obs("Likert constants: range of each constant that still reproduces every item of the scale")
rs = np.random.RandomState(42)
rs.random_sample(6 * N)
general = rs.standard_normal(N)
Z = {k: rs.standard_normal((N, SCALE[k].shape[1] + 1)) for k in ("SLQ", "SOC", "PSB", "SR")}
small = (D["Q6_TeamSize"] <= 2).astype(float)
names = ["mean", "a (general)", "b (scale factor)", "c (item noise)", "s (small team)"]
for k in ("SLQ", "SOC", "PSB", "SR"):
    A_ub, b_ub = [], []
    for j in range(SCALE[k].shape[1]):
        A = np.column_stack([np.ones(N), general, Z[k][:, 0], Z[k][:, j + 1], small])
        y = SCALE[k][:, j]
        for i in range(N):
            if y[i] > 1:
                A_ub.append(-A[i]); b_ub.append(-(y[i] - 0.5))
            if y[i] < 5:
                A_ub.append(A[i]); b_ub.append(y[i] + 0.5)
    A_ub, b_ub = np.array(A_ub), np.array(b_ub)
    parts = []
    for p in range(5):
        lo = linprog(np.eye(5)[p], A_ub=A_ub, b_ub=b_ub, bounds=[(None, None)] * 5, method="highs")
        hi = linprog(-np.eye(5)[p], A_ub=A_ub, b_ub=b_ub, bounds=[(None, None)] * 5, method="highs")
        parts.append(f"{names[p]} {lo.fun:.4f} to {-hi.fun:.4f}")
    print(f"   {k}: " + "; ".join(parts))
print("   (replay.py uses SLQ 3.6/0.3/0.5/0.95/0, SOC 3.67/0.3/0.5/0.9/0.12, "
      "PSB 3.988/0.36/0.5/0.85/0.048, SR 4.085/0.36/0.5/0.85/0.06)")

# -------------------------------------------------------------------------------------------
obs("Table 1 (sample characteristics): article counts vs the file")
T1 = {"Q1_Gender": [302, 433], "Q2_Grade": [251, 264, 149, 56, 15], "Q3_Major": [294, 301, 72, 68],
      "Q5_Duration": [223, 291, 152, 69], "Q6_TeamSize": [187, 254, 181, 113]}
same = total = 0
for c, art in T1.items():
    f = [int((D[c] == k).sum()) for k in range(1, len(art) + 1)]
    same += sum(a == b for a, b in zip(art, f))
    total += len(art)
    print(f"   {c:12s} article {art}  file {f}")
print(f"   {same} of {total} Table 1 counts equal the file's count")

obs("Table 2 (Cronbach's alpha): article vs the file")
T2 = {"SLQ": 0.764, "SOC": 0.791, "PSB": 0.818, "SR": 0.812}
for k, a_art in T2.items():
    X = SCALE[k]
    kk = X.shape[1]
    alpha = kk / (kk - 1) * (1 - X.var(0, ddof=1).sum() / X.sum(1).var(ddof=1))
    print(f"   {k:4s} article {a_art:.3f}  file {alpha:.3f}")

obs("Table 4 (mean, SD of scale scores): article vs the file")
T4 = {"SLQ": (3.61, 0.72), "SOC": (3.72, 0.75), "PSB": (4.02, 0.68), "SR": (4.11, 0.65)}
for k, (m, s) in T4.items():
    print(f"   {k:4s} article {m:.2f} +/- {s:.2f}  file {SCORE[k].mean():.2f} +/- {SCORE[k].std(ddof=1):.2f}")

obs("Table 3 / Figure 2 (Pearson r between scale scores): article vs the file")
T3 = {("SLQ", "SOC"): 0.582, ("SLQ", "PSB"): 0.493, ("SLQ", "SR"): 0.511,
      ("SOC", "PSB"): 0.615, ("SOC", "SR"): 0.598, ("PSB", "SR"): 0.632}
for (x, y), r_art in T3.items():
    r = np.corrcoef(SCORE[x], SCORE[y])[0, 1]
    print(f"   {x}-{y:4s} article {r_art:.3f}  file {r:.3f}")
print("   (Figure 2 prints 0.672 for PSB-SR; Table 3 prints 0.632)")


def ttest_rows(label, mask, art):
    print(f"   {label}: file n = {mask.sum()} vs {(~mask).sum()} (article {art['n']})")
    for k, (m1, s1, m2, s2, t_art) in art["rows"].items():
        a, b = SCORE[k][mask], SCORE[k][~mask]
        t, p = stats.ttest_ind(a, b)
        print(f"      {k:4s} article {m1:.2f}+/-{s1:.2f} vs {m2:.2f}+/-{s2:.2f}, t = {t_art:5.2f}   "
              f"file {a.mean():.2f}+/-{a.std(ddof=1):.2f} vs {b.mean():.2f}+/-{b.std(ddof=1):.2f}, "
              f"t = {t:5.2f}, p = {p:.3f}")


obs("Tables 5-7 (group comparisons): article vs the file")
ttest_rows("Table 5, small (codes 1-2) vs large teams", D["Q6_TeamSize"] <= 2,
           {"n": "441 vs 294", "rows": {"SLQ": (3.65, 0.71, 3.55, 0.74, 1.82), "SOC": (3.89, 0.68, 3.47, 0.79, 7.93),
                                        "PSB": (4.08, 0.65, 3.93, 0.71, 2.97), "SR": (4.16, 0.62, 4.03, 0.68, 2.71)}})
ttest_rows("Table 6, person-centred (codes 1-4) vs task-centred recipients", D["Q7_Target"] <= 4,
           {"n": "469 vs 266", "rows": {"PSB": (4.12, 0.64, 3.85, 0.71, 4.56)}})
ttest_rows("Table 7, short (codes 1-2) vs long service (codes 3-4)", D["Q5_Duration"] <= 2,
           {"n": "514 vs 221", "rows": {"SOC": (3.64, 0.77, 3.90, 0.69, -4.29), "PSB": (3.98, 0.69, 4.12, 0.64, -2.57),
                                        "SR": (4.07, 0.66, 4.21, 0.62, -2.65)}})


def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + list(X))
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    r2 = 1 - resid.var() / y.var()
    return beta, r2


def z(x):
    return (x - x.mean()) / x.std(ddof=1)


obs("Table 8 (regression on SLQ sub-dimensions, standardised beta): article vs the file")
sub = {"meaningful service": (D["Q8_SLQ"] + D["Q9_SLQ"]) / 2,
       "curriculum integration": (D["Q10_SLQ"] + D["Q11_SLQ"]) / 2,
       "structured reflection": (D["Q12_SLQ"] + D["Q13_SLQ"]) / 2}
T8 = {"SR": ([0.150, 0.186, 0.344], 0.281), "PSB": ([0.175, 0.061, 0.271], 0.158)}
for k, (b_art, r2_art) in T8.items():
    beta, r2 = ols(z(SCORE[k]), [z(v) for v in sub.values()])
    print(f"   {k:4s} article beta {b_art}, R2 {r2_art}   file beta "
          f"{[round(float(b), 3) for b in beta[1:]]}, R2 {r2:.3f}   (items Q8-9, Q10-11, Q12-13 assumed)")

obs("Table 9 (mediation, standardised, gender and grade controlled): article vs the file")
ctrl = [z(D["Q1_Gender"].astype(float)), z(D["Q2_Grade"].astype(float))]
a_path, r2m = ols(z(SCORE["SOC"]), [z(SCORE["SLQ"])] + ctrl)
print(f"   path a: article 0.581 (R2 0.338)   file {a_path[1]:.3f} (R2 {r2m:.3f})")
for k, (b_art, cp_art, c_art) in {"SR": (0.420, 0.267, 0.511), "PSB": (0.526, 0.187, 0.493)}.items():
    bb, r2 = ols(z(SCORE[k]), [z(SCORE["SOC"]), z(SCORE["SLQ"])] + ctrl)
    cc, _ = ols(z(SCORE[k]), [z(SCORE["SLQ"])] + ctrl)
    ind = a_path[1] * bb[1]
    print(f"   {k:4s} article b {b_art}, c' {cp_art}, c {c_art}, indirect {b_art * 0.581:.3f}   "
          f"file b {bb[1]:.3f}, c' {bb[2]:.3f}, c {cc[1]:.3f}, indirect {ind:.3f} "
          f"({100 * ind / cc[1]:.1f}% of c)")

obs("Harman's single-factor test (first unrotated component of the 26 items)")
X = np.column_stack([D[c] for c in COLS[7:]]).astype(float)
ev = np.linalg.eigvalsh(np.corrcoef(X.T))[::-1]
print(f"   article 28.43% of variance; file {100 * ev[0] / ev.sum():.2f}%")

# -------------------------------------------------------------------------------------------
obs("Figure 1 and Figure 2 compared with the file (figure_comparison.csv, from make_overlays.py)")
fc = HERE / "figure_comparison.csv"
if fc.is_file():
    for r in csv.DictReader(open(fc, encoding="utf-8")):
        print(f"   {r['figure']} {r['element']}: figure {r['figure_value']}, file {r['file_value']}, "
              f"difference {r['difference']} ({r['readout']})")
else:
    print("   figure_comparison.csv not found; run make_overlays.py")
