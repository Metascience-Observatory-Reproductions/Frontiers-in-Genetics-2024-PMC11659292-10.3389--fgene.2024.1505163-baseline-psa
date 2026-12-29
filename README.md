# Reproducing data in "Real-world efficacy and safety of combined first-line treatment with PARP inhibitors and novel hormonal therapy in mCRPC patients with HRR gene mutations" with a random number generator

**Summary**

- All 41 values of the column **Baseline PSA** in "Supplemental Table 2: Patient baseline data" (supplementary file DataSheet1.docx) equal NumPy's legacy generator after `np.random.seed(42)`: |20.1 + 15 z| rounded to 0.1, for 41 consecutive normal draws. Five of the draws are negative, and the table prints them as positive numbers.
- In the same stream, all 41 values of **ECOG Score** equal `np.random.choice([0, 1], p=[0.29, 0.71])`, and the split of **Gleason Score** into 6–7 vs 8–10 (the grouping Table 1 reports) equals a two-way `choice()` on the 41 uniform draws that come right after the PSA draws. The individual Gleason scores (6, 7, 8, 9, 10) are not reproduced.
- The paper presents the table as patient data from medical records: "We meticulously collected demographic and baseline characteristics from the hospital's electronic medical records system, such as age at diagnosis, Gleason score, tumor stage, treatment history, imaging results, and PSA levels" (Methods). The article does not mention simulated or generated values.
- Table 1's ECOG and Gleason-group counts, 40 of Fig. 1D's 41 PSA-change bars (within ±1.5%) and the Cohort A PSA50 rate all agree with these supplementary values; the remaining bar (about −99%, Cohort B) cannot follow from the sheet, where patient 25's baseline PSA is 0. Table 1's per-cohort baseline-PSA medians (15.5 and 10.4) do not: the sheet gives 15.95 and 14.0.

## Paper

Andong Guo, Chenrui Wu, Jishuang Cao, Kejia Zhu, Sentai Ding. "Real-world efficacy and safety of combined first-line treatment with PARP inhibitors and novel hormonal therapy in mCRPC patients with HRR gene mutations". *Frontiers in Genetics* 15:1505163 (2024). DOI: [10.3389/fgene.2024.1505163](https://doi.org/10.3389/fgene.2024.1505163). Europe PMC: [PMC11659292](https://europepmc.org/article/PMC/PMC11659292).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at <https://doi.org/10.3389/fgene.2024.1505163> and download its supplementary file `DataSheet1.docx` (Supplementary Material section, <https://www.frontiersin.org/articles/10.3389/fgene.2024.1505163/full#supplementary-material>). The second table in the file is "Supplemental Table 2: Patient baseline data". The values are in its columns `Baseline PSA` (fifth column) and `ECOG Score` (fourth column), patients 1–41; `Gleason Score` is the sixth column. `supplemental_table_2_baseline.csv` in this repository is a transcription of that table, all rows and columns, and `supplemental_table_1_response.csv` of "Supplemental Table 1: Patient treatment response and survival data", so you can check both against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Genetics-2024-PMC11659292-10.3389--fgene.2024.1505163-baseline-psa.git
   cd Frontiers-in-Genetics-2024-PMC11659292-10.3389--fgene.2024.1505163-baseline-psa
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (what `np.random.seed` sets), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Baseline PSA (patients 1-41): 41 of 41 reproduced by round(|20.1 + 15 z|, 1), NumPy seed 42, normal draws 373-413; largest |published - generated| 0.049
     negative draws printed as their absolute value: patients 1, 22, 27, 29, 33
   ECOG Score (patients 1-41): 41 of 41 reproduced by choice([0, 1], p=[0.29, 0.71]), uniform draws 84-124
   Gleason group 6-7 / 8-10 (patients 1-41): 41 of 41 equal choice(["6-7", "8-10"], p=[0.45, 0.55]), uniform draws 522-562; the printed Gleason scores are not reproduced

   82 of 82 published cells reproduced (Baseline PSA and ECOG Score); compare.csv written.
   ```
   Success is the last line `82 of 82 ...` and exit status 0. The script writes `compare.csv`, with the published value, the generated value and their difference for every patient.
5. **Check it by hand, without this repository's code.** Paste this into a Python session with NumPy:
   ```python
   import numpy as np
   np.random.seed(42)
   np.random.randint(0, 2**16)
   np.random.random_sample(84 + 41 + 339)
   np.random.normal(20.1, 15, 1)
   psa = np.abs(np.random.normal(20.1, 15, 41))
   print(np.round(psa[:5], 1))
   ```
   It prints `[16.8 21.   7.4 40.5 15.8]`. These equal the `Baseline PSA` cells of patients 1–5 in Supplemental Table 2:

   | printed | Supplemental Table 2, Baseline PSA |
   |---|---|
   | 16.8 | patient 1: 16.8 |
   | 21.0 | patient 2: 21 |
   | 7.4 | patient 3: 7.4 |
   | 40.5 | patient 4: 40.5 |
   | 15.8 | patient 5: 15.8 |

## Dataset

DataSheet1.docx holds three tables with one row per patient (41 patients): treatment response and survival (Supplemental Table 1), baseline data (Supplemental Table 2: Cohort, Age, ECOG Score, Baseline PSA, Gleason Score, Metastasis Site, HRR_Mutation) and adverse reactions (Supplemental Table 3).

What the paper says:

- Methods: "We meticulously collected demographic and baseline characteristics from the hospital's electronic medical records system, such as age at diagnosis, Gleason score, tumor stage, treatment history, imaging results, and PSA levels."
- Results: "Table 1 outlines the baseline characteristics of the 41 patients enrolled, stratified before treatment into two groups".
- Ethics statement: "Written informed consent was obtained from all participants involved in the study".
- Data availability statement: "The original contributions presented in the study are included in the article/Supplementary Material, further inquiries can be directed to the corresponding author."
- The only sentence with "random" about this study is a limitation: "as a single-center real-world study with a small patient cohort, random factors may not have been eliminated, and information bias was possible" (Discussion). The article does not mention simulation, synthetic data or a seed.

## Finding

The complete program. Run it as it stands with NumPy:

```python
import numpy as np

n_patients = 41
np.random.seed(42)

# One 32-bit word and 84 uniform draws come first. No column of the
# supplementary tables was found to use them.
np.random.randint(0, 2**16)
np.random.random_sample(84)

# ECOG Score (uniform draws 84-124): 0 with probability 0.29, otherwise 1
ecog = np.random.choice([0, 1], n_patients, p=[0.29, 0.71])

# 339 uniform draws and one normal draw that no column was found to use
np.random.random_sample(339)
np.random.normal(20.1, 15, 1)

# Baseline PSA, ng/mL: normal with mean 20.1 and SD 15, negative draws
# made positive, rounded to 0.1
baseline_psa = np.round(np.abs(np.random.normal(20.1, 15, n_patients)), 1)

# Gleason score group (only the 6-7 / 8-10 grouping matches the table)
gleason_group = np.random.choice(['6-7', '8-10'], n_patients, p=[0.45, 0.55])

for patient in range(n_patients):
    print(patient + 1, ecog[patient], baseline_psa[patient], gleason_group[patient])
```

- **Baseline PSA**: normal, mean 20.1, SD 15, absolute value, rounded to 0.1 ng/mL, in patient order 1–41. The draws for patients 1, 22, 27, 29 and 33 are negative (−16.788, −0.187, −4.802, −2.289, −5.855), and the table prints 16.8, 0.2, 4.8, 2.3 and 5.9. Patient 25's draw is 0.032, printed as 0. On a 0.01 grid over 19–21 and 14–16, only the constants 20.1 and 15.0 reproduce all 41 values (`screen/extra_searches.py`).
- **ECOG Score**: any probability of 0 above 0.2747 and up to 0.2956 gives the same 41 values; 0.29 is used here. The table has 12 zeros and 29 ones.
- **Gleason group**: any probability of "6–7" above 0.4205 and up to 0.4762 gives the published 17 / 24 split. The printed scores within each group (6 or 7; 8, 9 or 10) do not follow from these draws (see "Not explained").
- **How the extra columns were found.** The screen flagged Baseline PSA (patients 2–21). ECOG and the Gleason grouping turned up in a search of every 41-draw window of the first 3,900 uniform draws of two streams (`screen/extra_searches.py`, 46,800 windows over six categorical columns). That search found exactly these two perfect splits. For a perfect split of a 12/29 column (ECOG) the chance per window is 2.5e-10, and of a 17/24 column (Gleason group) 1.3e-11. Over the 7,800 windows searched per column, that is about 2e-6 and 1e-7 expected by chance.
- Table 1's ECOG (12 / 29) and Gleason 6–7 / 8–10 (17 / 24) counts, overall and per cohort, equal the counts in these generated columns (`checks.py`, observation 2).
- The paper does not say that any of these values were simulated.

To run and check the program, see "How to reproduce".

## Published vs generated values

Built from `compare.csv`. All 41 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">Patient ID</th><th rowspan="2">Cohort</th><th colspan="3">Baseline PSA (ng/mL)</th><th colspan="2">ECOG Score</th><th colspan="2">Gleason Score group</th></tr>
<tr><th>published</th><th>generated</th><th>normal draw, 20.1 + 15 z</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>A</td><td>16.8</td><td>16.8</td><td>-16.788</td><td>1</td><td>1</td><td>8-10 (8)</td><td>8-10</td></tr>
<tr><td>2</td><td>A</td><td>21</td><td>21.0</td><td>20.961</td><td>1</td><td>1</td><td>8-10 (9)</td><td>8-10</td></tr>
<tr><td>3</td><td>A</td><td>7.4</td><td>7.4</td><td>7.438</td><td>1</td><td>1</td><td>6-7 (6)</td><td>6-7</td></tr>
<tr><td>4</td><td>A</td><td>40.5</td><td>40.5</td><td>40.482</td><td>0</td><td>0</td><td>6-7 (7)</td><td>6-7</td></tr>
<tr><td>5</td><td>A</td><td>15.8</td><td>15.8</td><td>15.805</td><td>1</td><td>1</td><td>6-7 (6)</td><td>6-7</td></tr>
<tr><td>6</td><td>A</td><td>20.8</td><td>20.8</td><td>20.784</td><td>1</td><td>1</td><td>6-7 (7)</td><td>6-7</td></tr>
<tr><td>7</td><td>A</td><td>25.9</td><td>25.9</td><td>25.938</td><td>1</td><td>1</td><td>6-7 (7)</td><td>6-7</td></tr>
<tr><td>8</td><td>A</td><td>16.1</td><td>16.1</td><td>16.089</td><td>1</td><td>1</td><td>8-10 (9)</td><td>8-10</td></tr>
<tr><td colspan="9"><i>rows not shown: see compare.csv</i></td></tr>
<tr><td>20</td><td>A</td><td>27</td><td>27.0</td><td>27.041</td><td>1</td><td>1</td><td>6-7 (7)</td><td>6-7</td></tr>
<tr><td>21</td><td>A</td><td>4.5</td><td>4.5</td><td>4.487</td><td>0</td><td>0</td><td>8-10 (9)</td><td>8-10</td></tr>
<tr><td>22</td><td>A</td><td>0.2</td><td>0.2</td><td>-0.187</td><td>1</td><td>1</td><td>8-10 (10)</td><td>8-10</td></tr>
<tr><td>23</td><td>B</td><td>11.7</td><td>11.7</td><td>11.724</td><td>1</td><td>1</td><td>6-7 (7)</td><td>6-7</td></tr>
<tr><td>24</td><td>B</td><td>8.1</td><td>8.1</td><td>8.126</td><td>0</td><td>0</td><td>6-7 (6)</td><td>6-7</td></tr>
<tr><td>25</td><td>B</td><td>0</td><td>0.0</td><td>0.032</td><td>1</td><td>1</td><td>6-7 (7)</td><td>6-7</td></tr>
<tr><td>26</td><td>B</td><td>15.2</td><td>15.2</td><td>15.249</td><td>1</td><td>1</td><td>8-10 (9)</td><td>8-10</td></tr>
<tr><td>27</td><td>B</td><td>4.8</td><td>4.8</td><td>-4.802</td><td>1</td><td>1</td><td>8-10 (8)</td><td>8-10</td></tr>
<tr><td colspan="9"><i>rows not shown: see compare.csv</i></td></tr>
<tr><td>38</td><td>B</td><td>18.5</td><td>18.5</td><td>18.480</td><td>1</td><td>1</td><td>8-10 (9)</td><td>8-10</td></tr>
<tr><td>39</td><td>B</td><td>43</td><td>43.0</td><td>43.007</td><td>1</td><td>1</td><td>8-10 (9)</td><td>8-10</td></tr>
<tr><td>40</td><td>B</td><td>10.9</td><td>10.9</td><td>10.863</td><td>0</td><td>0</td><td>8-10 (9)</td><td>8-10</td></tr>
<tr><td>41</td><td>B</td><td>41.6</td><td>41.6</td><td>41.643</td><td>1</td><td>1</td><td>8-10 (9)</td><td>8-10</td></tr>
</table>

The Gleason group column shows the published score in brackets. Only the group is compared.

## Figure 1D compared with the supplementary tables

Fig. 1D is a waterfall plot of the "changes in PSA levels from baseline for each patient" (Figure 1 legend), sorted from largest to smallest and coloured by cohort. It is a raster image in the article PDF. `make_overlays.py` calibrates the panel from its own tick marks (100 and −100 on the y axis, patients 1 and 41 on the x axis), measures the 41 bars, and pairs them, cohort by cohort and both sorted, with 100 × (post-treatment PSA − baseline PSA) / baseline PSA from Supplemental Tables 1 and 2. A bar is read to about ±1 pixel, which is ±0.7%.

| panel | cohort | bars | finite table values | within ±1.5% | largest difference |
|---|---|---|---|---|---|
| 1D | A | 22 | 22 | 22 | 1.4% |
| 1D | B | 19 | 18 | 18 | 0.8% |

- Cohort A: every bar equals the change computed from the tables, which use the generated baseline PSA values.
- Cohort B: 18 of 19 bars equal the computed change. The figure has one more Cohort B bar (bar 37, about −99%) than the table has finite changes. Patient 25's baseline PSA is printed as 0 (generated 0.032) and its post-treatment PSA is 0.06, so its change from baseline cannot be computed from the table.

## Figure overlays

Red dashes: 100 × (post − baseline) / baseline computed from the supplementary tables (every baseline value is reproduced by the generator), drawn at each paired bar. Grey ring: the bar with no table value.

![Fig. 1D: published, and with the Supplemental Table 1-2 values drawn on top](overlays/figure_1D_overlay.png)

Fig. 1D of Guo et al. 2024 (CC BY 4.0), with the Supplemental Table 1-2 values drawn on top.

## Supporting observations

`python checks.py` prints nine numbered observations. In brief:

1. **Baseline PSA summaries.** Table 1 gives median (IQR) 15.5 (9.6–27.0) overall, the same entry for Cohort A, and 10.4 (5.9–22.2) for Cohort B. The 41 sheet values give an overall median of 15.5, but medians of 15.95 (Cohort A) and 14.0 (Cohort B). No quartile method reproduces 9.6–27.0 overall.
2. **Other Table 1 rows.** Age (median and range), ECOG, Gleason 6–7 / 8–10, and bone, liver and lung metastases agree overall and per cohort. Lymph node metastases (published 22 / 13 / 9, sheet 20 / 11 / 9) and the per-cohort enzalutamide / abiraterone split (published A 4 / 18, B 3 / 16; sheet A 2 / 20, B 5 / 14) differ.
3. **Cohort definition.** Results: "Cohort A, comprising 22 patients with at least one mutation in the BRCA1, BRCA2, or ATM genes". In the sheet, 11 of the 22 Cohort A patients have another gene (FANCA, CDK12, CHEK2, ABRAXAS1, ATR, RAD51B), and 11 of the 19 Cohort B patients have BRCA1, BRCA2 or ATM.
4. **Genes.** The HRR_Mutation counts equal the Figure 1C legend (12 BRCA2, 9 CDK12, 8 ATM and so on).
5. **PSA50.** Cohort A gives 18 of 22 = 81.8%, as published. Cohort B gives 13 of 19 = 68.4% against the published 73.7%; counting patient 25 (baseline 0) as a responder gives 14 of 19 = 73.7%.
6. **Response.** The evaluation at the last follow-up in Supplemental Table 1 gives Figure 1B's counts, and ORR 54.5% / 42.1% and DCR 72.7% / 47.4% (published 54.6%, 42.1%, 72.7%, 47.4%).
7. **CR patients.** The Discussion gives the PSA of the two CR patients as "0.038 and 0.057". Supplemental Table 1 has 0.038 (patient 1) and 0.19 (patient 9); 0.057 does not appear.
8. **Printing.** Eight Baseline PSA cells are printed as whole numbers (21, 18, 9, 27, 0, 46, 14, 43); the generated values round to x.0 at 0.1.
9. **Figure 1D.** As in the table above.

## Not explained

- **Gleason scores within each group.** The printed scores are not a step function of the same draws: any ordering of the five scores matches at most 32 of 41. Searched within each group, 6 vs 7 (17 patients) splits perfectly at 3 windows, about the 2.5 expected by chance, and 8 / 9 / 10 (24 patients) at none (`screen/extra_searches.py`).
- **Age, Metastasis Site, HRR_Mutation, Cohort** and the columns of Supplemental Tables 1 and 3 were not reproduced. `rngdetect screen` (CPU, one column per file) found no match for Age, ECOG Score, Gleason Score, Current Medication Cycles or Post-Treatment PSA (`screen/`; ECOG's `choice()` threshold is not a recipe the screen tests). Baseline PSA, screened as a positive control, is found as two blocks of the same stream: patients 2–21 (normal draws 374–393) and 34–41 (406–413). The screen fits a + b z without the absolute value, so its blocks stop at the negative draws. The threshold-split search found nothing for Cohort, Metastasis Site or HRR_Mutation.
- **Stream gaps.** One 32-bit word and uniform draws 0–83 before ECOG, and uniform draws 125–463 plus one normal draw between ECOG and Baseline PSA, are not matched to any column.
- **Patient 25.** Fig. 1D has a Cohort B bar at about −99% where the table's baseline of 0 gives no finite change.

## Open checks

- The exact probabilities passed to `choice()` cannot be recovered: any value in the intervals above gives the same columns.
- No earlier version of this work (preprint, thesis, conference abstract) was searched for beyond the article itself.
- Table 1's per-cohort PSA summaries, the Cohort B PSA50 rate and the "0.057" CR value do not follow from the supplementary tables. Which values they were computed from is open.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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

- `np.random.randint(0, 2**16)` stands for one 32-bit word drawn after seeding. Any call that uses an odd number of words (for example `randint`, `shuffle` or `choice` without probabilities) puts the later double-precision draws on the same alignment.
- Uniform draws are numbered from 0 after that word. `np.random.normal` uses the legacy polar method: pairs of uniforms, with rejections, two normals per accepted pair, and the second normal cached for the next call. Baseline PSA uses the pairs at uniform draws 464–521. In the screen's numbering, which counts normals as if the whole stream were normal draws, these are normal draws 373–413. Normal draw 372, the first of the pair at uniforms 464–465, goes to a call not identified, and patient 1 takes the cached second value.
- Any even number of uniforms before a normal call keeps the pair boundaries of an all-normal stream. That is why the 84 + 41 + 339 = 464 uniforms before the PSA call leave its draws at the screen's positions.
- `choice(a, p=...)` draws one uniform per value and returns the first category whose cumulative probability exceeds it.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | DataSheet1.docx, Supplemental Table 2, column 'Baseline PSA', patients 2-21 | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(20.1, 15, 394)` | — | 374–393 | 20 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `supplemental_table_2_baseline.csv` | Supplemental Table 2 (DataSheet1.docx), transcribed: all 41 rows and 8 columns |
| `supplemental_table_1_response.csv` | Supplemental Table 1 (DataSheet1.docx), transcribed: all 41 rows and 13 columns |
| `replay.py` | regenerates ECOG Score, Baseline PSA and the Gleason grouping, compares every cell, writes `compare.csv` |
| `compare.csv` | published, generated (exact) and diff per patient, plus the underlying draws |
| `checks.py` | Table 1, Figure 1B–D, PSA50 and text checks recomputed from the supplementary tables |
| `make_overlays.py` | measures Fig. 1D's bars in the article PDF, writes `figure_comparison.csv`, `figure_1D_bars.csv` and `overlays/figure_1D_overlay.png` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv`, `figure_1D_bars.csv` | the Fig. 1D comparison per cohort and per bar |
| `overlays/figure_1D_overlay.png` | Fig. 1D as published and with the table values drawn on top |
| `screen/extra_searches.py`, `screen/extra_searches_output.txt` | the search for categorical columns drawn by `choice()`, the probability intervals, the Gleason-score fits and the Baseline PSA constant grid |
| `screen/inputs/`, `screen/out/` | the columns screened with `rngdetect screen` and its output |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) declare that financial support was received for the research, authorship, and/or publication of this article. Shandong Province Natural Science Foundation Joint Fund, No. ZR2023LZL005; Jinan Clinical Medicine Science and Technology Innovation Program."
