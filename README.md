# Reproducing data in "Building a sense of community in service-learning and its association with college students’ prosocial behavior and social responsibility" with a random number generator

**Summary**

- Every cell of the supplementary dataset `Dataset_Cleaned_N735.xlsx` (735 rows × 33 columns,
  24,255 cells) is equal to the output of one short NumPy program seeded with 42. Q4_Participation
  is the constant 1; the other 23,520 cells come from the generator.
- Demographic codes (Q1–Q3, Q5–Q7) are `np.random.choice` draws with fixed probabilities; the 26
  Likert items (Q8–Q33) are rounded sums of normal draws: one general factor, one factor per scale,
  one noise per item, plus a fixed shift for small teams.
- The paper describes the data as answers to "a cross-sectional questionnaire survey", and no
  simulation is mentioned.
- None of the article's reported statistics can be recomputed from the file: the scale
  correlations are 0.19–0.30 in the file and 0.493–0.632 in Table 3; 2 of 19 Table 1 counts match.

**Paper.** Xiao W. "Building a sense of community in service-learning and its association with
college students’ prosocial behavior and social responsibility." *Frontiers in Psychology* 2026;
17: 1796279, published 24 March 2026.
[doi:10.3389/fpsyg.2026.1796279](https://doi.org/10.3389/fpsyg.2026.1796279) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13055623).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** The article's single supplementary file is `Data_Sheet_1.ZIP`
   (on the article page, <https://doi.org/10.3389/fpsyg.2026.1796279>, under Supplementary
   Material; also at <https://pmc-oa-opendata.s3.amazonaws.com/PMC13055623.1/Data_Sheet_1.ZIP>).
   Unzip it and open `Dataset_Cleaned_N735.xlsx`, sheet `肖微--Dataset_Cleaned_N735`, cells
   A2:AG736 (columns Q1_Gender to Q33_SR, one row per respondent). `Dataset_Cleaned_N735.csv` in
   this repository is a transcription of those cells, with a `sheet_row` column added.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Psychology-2026-PMC13055623-10.3389--fpsyg.2026.1796279-service-learning-survey.git
   cd Frontiers-in-Psychology-2026-PMC13055623-10.3389--fpsyg.2026.1796279-service-learning-survey
   ```
3. **Install** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream, `choice` and
   `normal` have not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Dataset_Cleaned_N735.xlsx, 735 rows; NumPy RandomState(42)
     demographic codes (np.random.choice):
       Q1_Gender         735 of 735
       Q2_Grade          735 of 735
       Q3_Major          735 of 735
       Q4_Participation  735 of 735   (constant 1, no draw)
       Q5_Duration       735 of 735
       Q6_TeamSize       735 of 735
       Q7_Target         735 of 735
     SLQ items Q8-Q13: 4410 of 4410
     SOC items Q14-Q21: 5880 of 5880
     PSB items Q22-Q27: 4410 of 4410
     SR items Q28-Q33: 4410 of 4410

   24255 of 24255 cells reproduced (23520 from the seed-42 stream, 735 constant).
   ```
   Success is the last line `24255 of 24255 cells reproduced` and exit status 0. It writes
   `compare.csv`: for every row and column the published value, the generated value and their
   difference.
5. **Check it by hand, without this repository's code.** In any Python session with NumPy:
   ```python
   import numpy as np
   np.random.seed(42)
   gender = np.random.choice([1, 2], 735, p=[0.4, 0.6])
   grade = np.random.choice([1, 2, 3, 4, 5], 735, p=[0.35, 0.35, 0.2, 0.08, 0.02])
   print("Q1_Gender rows 2-6:", gender[:5])
   print("Q2_Grade  rows 2-6:", grade[:5])
   ```
   prints
   ```
   Q1_Gender rows 2-6: [1 2 2 2 1]
   Q2_Grade  rows 2-6: [3 2 3 2 2]
   ```
   which are cells A2:A6 (Q1_Gender = 1, 2, 2, 2, 1) and B2:B6 (Q2_Grade = 3, 2, 3, 2, 2) of the
   sheet.

## Dataset

The Methods say: "A cross-sectional questionnaire survey was conducted with 735 Chinese university
students who had participated in service-learning." Section 3.1 (Participants): "The survey was
conducted from October to November 2025" and "A total of 760 questionnaires were collected."
The data availability statement reads: "The original contributions presented in the study are
included in the article/Supplementary material". The ZIP also holds a coding book
(`Data Coding Book.docx`) that describes the sheet's codes.

The sheet's columns are the questionnaire answers: gender, year, major, participation, service
duration, team size, service recipients, and four Likert scales — service-learning quality (SLQ,
Q8–Q13), sense of community (SOC, Q14–Q21), prosocial behavior (PSB, Q22–Q27) and social
responsibility (SR, Q28–Q33). The article's Tables 1–9 and Figures 1–4 report statistics of these
variables.

## Finding

```python
import csv

import numpy as np

np.random.seed(42)
n = 735  # respondents

# Demographic and project codes: one np.random.choice call per column, in sheet order
gender = np.random.choice([1, 2], n, p=[0.4, 0.6])                          # Q1_Gender
grade = np.random.choice([1, 2, 3, 4, 5], n, p=[0.35, 0.35, 0.2, 0.08, 0.02])  # Q2_Grade
major = np.random.choice([1, 2, 3, 4], n, p=[0.4, 0.4, 0.1, 0.1])            # Q3_Major
participation = np.ones(n, dtype=int)                                         # Q4_Participation (no draw)
duration = np.random.choice([1, 2, 3, 4], n, p=[0.3, 0.4, 0.2, 0.1])         # Q5_Duration
team_size = np.random.choice([1, 2, 3, 4], n, p=[0.25, 0.35, 0.25, 0.15])    # Q6_TeamSize
target = np.random.choice([1, 2, 3, 4, 5, 6, 7], n,
                          p=[0.25, 0.15, 0.05, 0.2, 0.15, 0.15, 0.05])        # Q7_Target

# One "general" factor per respondent, shared by all four scales
general = np.random.normal(0, 1, n)
small_team = (team_size <= 2).astype(float)   # 1 for "2-5" and "6-10 members"

data = {"Q1_Gender": gender, "Q2_Grade": grade, "Q3_Major": major,
        "Q4_Participation": participation, "Q5_Duration": duration,
        "Q6_TeamSize": team_size, "Q7_Target": target}

# Likert scales: (name, first question number, items, mean, general weight,
#                 item-noise weight, small-team shift)
scales = [("SLQ", 8, 6, 3.6, 0.3, 0.95, 0.0),     # Q8-Q13  service-learning quality
          ("SOC", 14, 8, 3.67, 0.3, 0.9, 0.12),   # Q14-Q21 sense of community
          ("PSB", 22, 6, 3.988, 0.36, 0.85, 0.048),  # Q22-Q27 prosocial behaviour
          ("SR", 28, 6, 4.085, 0.36, 0.85, 0.06)]    # Q28-Q33 social responsibility
for name, first, k, mean, w_general, w_noise, shift in scales:
    z = np.random.normal(0, 1, (n, k + 1))   # column 0: the scale's own factor
    for j in range(k):                        # columns 1..k: one noise per item
        value = (mean + w_general * general + 0.5 * z[:, 0]
                 + w_noise * z[:, j + 1] + shift * small_team)
        data[f"Q{first + j}_{name}"] = np.clip(np.round(value), 1, 5).astype(int)

# Write the sheet: one row per respondent, columns Q1-Q33
with open("Dataset_Cleaned_N735.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(list(data))
    for i in range(n):
        writer.writerow([int(data[c][i]) for c in data])
```

- **Demographic codes.** Each column is one `np.random.choice` call over all 735 rows, in sheet
  order, with round probabilities (gender 40/60 %, team size 25/35/25/15 %, and so on).
  Q4_Participation is 1 in every row and takes no draw.
- **Likert items.** Each item is `round(mean + w·general + 0.5·scale factor + w_noise·noise +
  shift·small_team)`, clipped to 1–5. All four scales share the general factor; the scale factor
  is shared by the scale's items. Sense of community is 0.12 higher for team-size codes 1–2, and
  prosocial behavior and social responsibility are 0.048 and 0.06 higher.
- **The constants are not unique.** A range of values reproduces every cell (observation 2 of
  `checks.py`; for SOC the mean can be 3.6693–3.6710, the small-team shift 0.1186–0.1217). The
  program uses round values inside each range; for PSB and SR (mean 3.988 and 4.085, shift 0.048
  and 0.06) we did not find a rounder form.
- **Draw order.** Six `choice` calls use uniform draws 0–4409; the normal draws follow.
- The paper does not say that any of the values were simulated.

How to run and check it: see "How to reproduce" above.

## Published vs generated values

First six and last three rows, ten of the 33 columns (the rest are in `compare.csv`). For the
Likert items, `gen.` is the generated value after rounding and clipping, with the unrounded value
in brackets.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Q1_Gender</th><th colspan="2">Q2_Grade</th><th colspan="2">Q3_Major</th><th colspan="2">Q5_Duration</th><th colspan="2">Q6_TeamSize</th><th colspan="2">Q7_Target</th><th colspan="2">Q8_SLQ</th><th colspan="2">Q14_SOC</th><th colspan="2">Q22_PSB</th><th colspan="2">Q28_SR</th></tr>
<tr><td>2</td><td>1</td><td>1</td><td>3</td><td>3</td><td>2</td><td>2</td><td>4</td><td>4</td><td>2</td><td>2</td><td>2</td><td>2</td><td>3</td><td>3 <sub>(3.06)</sub></td><td>4</td><td>4 <sub>(4.22)</sub></td><td>5</td><td>5 <sub>(5.88)</sub></td><td>4</td><td>4 <sub>(4.20)</sub></td></tr>
<tr><td>3</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td><td>1</td><td>1</td><td>3</td><td>3</td><td>1</td><td>1</td><td>4</td><td>4 <sub>(3.62)</sub></td><td>5</td><td>5 <sub>(5.63)</sub></td><td>3</td><td>3 <sub>(3.13)</sub></td><td>5</td><td>5 <sub>(5.38)</sub></td></tr>
<tr><td>4</td><td>2</td><td>2</td><td>3</td><td>3</td><td>3</td><td>3</td><td>3</td><td>3</td><td>2</td><td>2</td><td>2</td><td>2</td><td>4</td><td>4 <sub>(3.98)</sub></td><td>4</td><td>4 <sub>(3.77)</sub></td><td>4</td><td>4 <sub>(3.55)</sub></td><td>5</td><td>5 <sub>(4.74)</sub></td></tr>
<tr><td>5</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td><td>1</td><td>1</td><td>3</td><td>3</td><td>6</td><td>6</td><td>1</td><td>1 <sub>(0.92)</sub></td><td>2</td><td>2 <sub>(2.36)</sub></td><td>3</td><td>3 <sub>(3.31)</sub></td><td>2</td><td>2 <sub>(1.71)</sub></td></tr>
<tr><td>6</td><td>1</td><td>1</td><td>2</td><td>2</td><td>1</td><td>1</td><td>4</td><td>4</td><td>3</td><td>3</td><td>2</td><td>2</td><td>3</td><td>3 <sub>(3.38)</sub></td><td>4</td><td>4 <sub>(4.28)</sub></td><td>3</td><td>3 <sub>(3.10)</sub></td><td>2</td><td>2 <sub>(2.46)</sub></td></tr>
<tr><td>7</td><td>1</td><td>1</td><td>2</td><td>2</td><td>2</td><td>2</td><td>3</td><td>3</td><td>1</td><td>1</td><td>5</td><td>5</td><td>4</td><td>4 <sub>(3.77)</sub></td><td>4</td><td>4 <sub>(4.23)</sub></td><td>4</td><td>4 <sub>(3.94)</sub></td><td>4</td><td>4 <sub>(4.13)</sub></td></tr>
<tr><td colspan="21"><i>rows 8-733: see compare.csv</i></td></tr>
<tr><td>734</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td><td>3</td><td>3</td><td>1</td><td>1</td><td>3</td><td>3 <sub>(3.45)</sub></td><td>5</td><td>5 <sub>(4.57)</sub></td><td>3</td><td>3 <sub>(3.21)</sub></td><td>3</td><td>3 <sub>(3.17)</sub></td></tr>
<tr><td>735</td><td>2</td><td>2</td><td>3</td><td>3</td><td>1</td><td>1</td><td>4</td><td>4</td><td>1</td><td>1</td><td>2</td><td>2</td><td>3</td><td>3 <sub>(3.30)</sub></td><td>3</td><td>3 <sub>(3.49)</sub></td><td>5</td><td>5 <sub>(5.48)</sub></td><td>3</td><td>3 <sub>(3.48)</sub></td></tr>
<tr><td>736</td><td>1</td><td>1</td><td>3</td><td>3</td><td>2</td><td>2</td><td>1</td><td>1</td><td>3</td><td>3</td><td>4</td><td>4</td><td>3</td><td>3 <sub>(3.12)</sub></td><td>5</td><td>5 <sub>(4.78)</sub></td><td>5</td><td>5 <sub>(4.61)</sub></td><td>4</td><td>4 <sub>(3.85)</sub></td></tr>
</table>

## Figures 1 and 2 compared with the dataset

| figure | element | in the figure | in the file | readout |
|---|---|---|---|---|
| Figure 1 | small teams (2-10 members) mean | 3.88 | 3.75 | bar top read off the image, +/-0.01; label printed 3.89 |
| Figure 1 | small teams (2-10 members) SEM | 0.033 | 0.029 | half the error bar read off the image, +/-0.005 |
| Figure 1 | small teams (2-10 members) n | 441 | 438 | printed under the bar |
| Figure 1 | large teams (11+ members) mean | 3.46 | 3.66 | bar top read off the image, +/-0.01; label printed 3.47 |
| Figure 1 | large teams (11+ members) SEM | 0.047 | 0.036 | half the error bar read off the image, +/-0.005 |
| Figure 1 | large teams (11+ members) n | 294 | 297 | printed under the bar |
| Figure 2 | r SLQ-SOC | 0.582 | 0.192 | printed in the cell |
| Figure 2 | r SLQ-PSB | 0.493 | 0.223 | printed in the cell |
| Figure 2 | r SLQ-SR | 0.511 | 0.244 | printed in the cell |
| Figure 2 | r SOC-PSB | 0.615 | 0.229 | printed in the cell |
| Figure 2 | r SOC-SR | 0.598 | 0.206 | printed in the cell |
| Figure 2 | r PSB-SR | 0.672 | 0.303 | printed in the cell |

- **Figure 1** (sense of community by team size) does not plot the file's values. Its bars stand
  at 3.88 and 3.46 (labels 3.89 and 3.47, n = 441 and 294); the file gives 3.75 (n = 438) for
  small teams and 3.66 (n = 297) for large teams. The printed bar labels differ by 0.42
  (3.89 − 3.47); the file's means differ by 0.09.
- **Figure 2** (correlation heat map) does not plot the file's correlations either: every
  off-diagonal value is 0.27–0.39 higher than in the file. Figure 2 prints 0.672 for
  prosocial behavior–social responsibility, where Table 3 prints 0.632.

## Figure overlays

Red: the statistic recomputed from the file (mean ± SEM, or Pearson r). Every cell of the file is
reproduced by the generator, so there are no file values in another colour.

![Fig. 1: published, and with the Dataset_Cleaned_N735 values drawn on top](overlays/figure_1_overlay.png)

Fig. 1 of Xiao 2026 (CC BY 4.0), with the Dataset_Cleaned_N735 values drawn on top.

![Fig. 2: published, and with the Dataset_Cleaned_N735 values drawn on top](overlays/figure_2_overlay.png)

Fig. 2 of Xiao 2026 (CC BY 4.0), with the Dataset_Cleaned_N735 values replotted beside it.

## Supporting observations (`python checks.py`)

1. **The codes are threshold functions of the aligned uniform draws.** Sorting each demographic
   column by its uniform draw gives non-decreasing codes with no exception (0 order violations in
   all six columns); shifting the stream by one draw gives 174–311 violations. For Q7_Target the
   codes fall in u 0.0000–0.2467, 0.2509–0.3995, 0.4002–0.4467, 0.4501–0.6498, 0.6564–0.7998,
   0.8010–0.9490, 0.9505–0.9977, the intervals set by p = 0.25, 0.15, 0.05, 0.2, 0.15, 0.15, 0.05.
2. **How tightly the Likert constants are fixed.** Linear programming over all items of a scale
   gives the range of each constant that still reproduces every cell; e.g. SLQ mean 3.5985–3.6015,
   general weight 0.2992–0.3014, noise weight 0.9489–0.9508, small-team shift −0.0018–0.0017.
3. **Table 1 counts differ from the file.** 2 of 19 counts are equal. Gender: 302/433 in Table 1,
   310/425 in the file; team size: 187/254/181/113 vs 189/249/200/97.
4. **Cronbach's α (Table 2)** is 0.764/0.791/0.818/0.812 in the article and 0.624/0.754/0.719/0.741
   in the file.
5. **Means and SDs (Table 4)**: 3.61 ± 0.72, 3.72 ± 0.75, 4.02 ± 0.68, 4.11 ± 0.65 in the article;
   3.53 ± 0.62, 3.71 ± 0.61, 3.92 ± 0.61, 4.01 ± 0.61 in the file.
6. **Correlations (Table 3)**: 0.493–0.632 in the article, 0.192–0.303 in the file.
7. **Group comparisons (Tables 5–7).** Small vs large teams, sense of community: t = 7.93 in
   Table 5, t = 2.00 in the file. Person- vs task-centred recipients, prosocial behavior: 4.12 vs
   3.85, t = 4.56 (n 469/266) in Table 6; 3.91 vs 3.95, t = −0.75 (n 492/243) in the file. Short vs
   long service, sense of community: 3.64 vs 3.90 in Table 7, 3.75 vs 3.64 in the file.
8. **Table 8** (sub-dimensions assumed to be Q8–9, Q10–11, Q12–13): R² 0.281 and 0.158 vs 0.060 and 0.050.
9. **Table 9**: path a 0.581 vs 0.195; indirect effects 0.244 and 0.306 vs 0.033 and 0.037.
10. **Harman's single-factor test**: 28.43 % vs 16.79 %.
11. **Figures 1 and 2**: the table above.

## Not explained

- How the article's statistics were obtained. None of Tables 1–9 or Figures 1–2 can be recomputed
  from the published file (observations 3–11); the file's group sizes, means, correlations and
  test statistics all differ.
- Whether the constants are the program's own. Any value inside the ranges of observation 2
  reproduces the sheet; the program's form (for example a shift written as a group mean
  difference) may differ from the one shown.
- Figures 3 and 4 repeat Table 9's numbers and are not compared separately.

## Open checks

- No earlier version (thesis, preprint, conference paper) by the author was found or searched for
  beyond the article itself.
- The sub-dimension items of Table 8 are not named in the article; observation 8 assumes two items
  each, in order.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-12).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `np.random.choice(a, size, p=p)` draws `size` uniforms with `random_sample` and returns the code
  whose cumulative probability interval contains each draw; six calls use 4,410 uniforms. The
  first `normal` call then starts a fresh polar-method pair, so no cached normal carries over.
- The screen flagged six blocks of Q7_Target under a linear map of the uniform stream (436 of 515
  claimed values exact); the off-by-one cells came from Q7's unequal probabilities, which the
  `choice` recipe above reproduces exactly.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Data_Sheet_1.ZIP/Dataset_Cleaned_N735.xlsx | `np.random.seed(42)`, then `-0.1380707390492933 + 7.224750500854955 * np.random.random_sample(3987)` | `rng(42)`, then `-0.1380707390492933 + 7.224750500854955 * rand(3987, 1)` | 3835–3986 | 111 of 136 |
| F1B2 | Data_Sheet_1.ZIP/Dataset_Cleaned_N735.xlsx | `np.random.seed(42)`, then `-0.033755195065166214 + 7.0678175550834705 * np.random.random_sample(4228)` | `rng(42)`, then `-0.033755195065166214 + 7.0678175550834705 * rand(4228, 1)` | 4097–4227 | 109 of 121 |
| F1B3 | Data_Sheet_1.ZIP/Dataset_Cleaned_N735.xlsx | `np.random.seed(42)`, then `-0.08741151219438328 + 7.113974280205843 * np.random.random_sample(4410)` | `rng(42)`, then `-0.08741151219438328 + 7.113974280205843 * rand(4410, 1)` | 4307–4409 | 74 of 91 |
| F1B4 | Data_Sheet_1.ZIP/Dataset_Cleaned_N735.xlsx | `np.random.seed(42)`, then `0.00030730617368050534 + 7.131648065641861 * np.random.random_sample(4095)` | `rng(42)`, then `0.00030730617368050534 + 7.131648065641861 * rand(4095, 1)` | 4027–4094 | 53 of 64 |
| F1B5 | Data_Sheet_1.ZIP/Dataset_Cleaned_N735.xlsx | `np.random.seed(42)`, then `-0.21982791582974676 + 7.2063257502725815 * np.random.random_sample(3735)` | `rng(42)`, then `-0.21982791582974676 + 7.2063257502725815 * rand(3735, 1)` | 3675–3734 | 45 of 54 |
| F1B6 | Data_Sheet_1.ZIP/Dataset_Cleaned_N735.xlsx | `np.random.seed(42)`, then `-0.36240949536879885 + 7.55998961948845 * np.random.random_sample(4042)` | `rng(42)`, then `-0.36240949536879885 + 7.55998961948845 * rand(4042, 1)` | 3988–4041 | 44 of 49 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Dataset_Cleaned_N735.csv` | the supplementary sheet, transcribed (735 rows, 33 columns, plus `sheet_row`) |
| `replay.py` | regenerates the sheet with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and diff for every cell |
| `checks.py` | fit tightness and the article's statistics recomputed from the file |
| `make_overlays.py` | Figures 1 and 2 compared with the file; writes `overlays/` and `figure_comparison.csv` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | figure values vs file values |
| `overlays/` | `figure_1_overlay.png`, `figure_2_overlay.png` |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "The author(s) declared that financial support was received for this work and/or its publication. This work was supported by the Postgraduate Research & Practice Innovation Program of Jiangsu Province (grant no. KYCX19_2096)."
