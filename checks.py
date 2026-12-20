"""Consistency checks that need no random-number generator: the supplementary tables of
Guo et al. 2024 (DataSheet1.docx, transcribed in supplemental_table_*.csv) against the numbers
the article reports. Run: python checks.py (after make_overlays.py for observation 9).
"""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
base = list(csv.DictReader(open(HERE / 'supplemental_table_2_baseline.csv', encoding='utf-8')))
resp = list(csv.DictReader(open(HERE / 'supplemental_table_1_response.csv', encoding='utf-8')))
assert [r['Patient ID'] for r in base] == [r['Patient ID'] for r in resp] == [str(i) for i in range(1, 42)]
cohort = np.array([r['Cohort'] for r in base])
psa = np.array([float(r['Baseline PSA']) for r in base])
groups = [('Overall', cohort != ''), ('Cohort A', cohort == 'A'), ('Cohort B', cohort == 'B')]
n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f'\n{n_obs}. {text}')


# 1 -------------------------------------------------------------------------------------------
obs('Baseline PSA, median (IQR), Table 1 vs the 41 per-patient values of Supplemental Table 2.')
table1_psa = {'Overall': '15.5 (9.6-27.0)', 'Cohort A': '15.5 (9.6-27.0)', 'Cohort B': '10.4 (5.9-22.2)'}
for name, m in groups:
    q = {meth: np.percentile(psa[m], [25, 50, 75], method=meth) for meth in ('linear', 'weibull', 'hazen')}
    print(f'   {name:9s} n={m.sum():2d}  Table 1: {table1_psa[name]:16s} sheet: median {np.median(psa[m]):.2f}; '
          + '; '.join(f'IQR {v[0]:.2f}-{v[2]:.2f} ({meth})' for meth, v in q.items()))
print('   The overall median (15.5) agrees; no quartile method gives 9.6-27.0 overall. Cohort A (15.95) and '
      'Cohort B (14.0) medians differ from Table 1 (15.5, 10.4). Table 1 prints the same entry for Overall and Cohort A.')

# 2 -------------------------------------------------------------------------------------------
obs('Other rows of Table 1 recomputed from Supplemental Tables 1-2 (published: Overall / A / B).')
age = np.array([int(r['Age']) for r in base])
ecog = np.array([int(r['ECOG Score']) for r in base])
gl = np.array([int(r['Gleason Score']) for r in base])
site = [r['Metastasis Site'] for r in base]
reg = [r['Treatment Regimen'] for r in resp]
published = {
    'Age median': ('70', '71', '68'), 'Age range': ('58-83', '58-82', '61-83'),
    'ECOG 0': ('12', '7', '5'), 'ECOG 1': ('29', '15', '14'),
    'Gleason 6-7': ('17', '11', '6'), 'Gleason 8-10': ('24', '11', '13'),
    'Bone metastases': ('36', '19', '17'), 'Liver metastases': ('2', '1', '1'),
    'Lung metastases': ('8', '3', '5'), 'Lymph node metastases': ('22', '13', '9'),
    'Enzalutamide': ('7', '4', '3'), 'Abiraterone': ('34', '18', '16'),
}
sheet = {}
for name, m in groups:
    idx = np.where(m)[0]
    sheet.setdefault('Age median', []).append(f'{np.median(age[m]):g}')
    sheet.setdefault('Age range', []).append(f'{age[m].min()}-{age[m].max()}')
    sheet.setdefault('ECOG 0', []).append(str((ecog[m] == 0).sum()))
    sheet.setdefault('ECOG 1', []).append(str((ecog[m] == 1).sum()))
    sheet.setdefault('Gleason 6-7', []).append(str((gl[m] <= 7).sum()))
    sheet.setdefault('Gleason 8-10', []).append(str((gl[m] >= 8).sum()))
    for label, key in [('Bone metastases', 'Bone'), ('Liver metastases', 'Liver'),
                       ('Lung metastases', 'Lung'), ('Lymph node metastases', 'Lymph')]:
        sheet.setdefault(label, []).append(str(sum(key in site[i] for i in idx)))
    sheet.setdefault('Enzalutamide', []).append(str(sum('Enzalutamide' in reg[i] for i in idx)))
    sheet.setdefault('Abiraterone', []).append(str(sum('Abiraterone' in reg[i] for i in idx)))
for k, pub in published.items():
    s = tuple(sheet[k])
    print(f'   {k:22s} published {" / ".join(pub):18s} sheet {" / ".join(s):18s} {"same" if s == pub else "DIFFERS"}')

# 3 -------------------------------------------------------------------------------------------
obs('Cohort definition. Results: "Cohort A, comprising 22 patients with at least one mutation in the BRCA1, '
    'BRCA2, or ATM genes, and Cohort B, consisting of 19 patients with mutations in other homologous HRR genes".')
core = {'BRCA1', 'BRCA2', 'ATM'}
for c in 'AB':
    genes = [r['HRR_Mutation'] for r in base if r['Cohort'] == c]
    print(f'   Cohort {c}: {len(genes)} patients; {sum(g in core for g in genes)} with BRCA1/BRCA2/ATM, '
          f'{sum(g not in core for g in genes)} with other genes; {dict(Counter(genes))}')

# 4 -------------------------------------------------------------------------------------------
obs('HRR genes, Supplemental Table 2 vs Figure 1C legend (12 BRCA2, 2 BRCA1, 8 ATM, 2 FANCA, 9 CDK12, 1 ATR, '
    '2 CHEK2, 2 ABRAXAS1, 1 PALB2, 1 RAD51B, 1 RAD51C).')
fig1c = {'BRCA2': 12, 'BRCA1': 2, 'ATM': 8, 'FANCA': 2, 'CDK12': 9, 'ATR': 1, 'CHEK2': 2, 'ABRAXAS1': 2,
         'PALB2': 1, 'RAD51B': 1, 'RAD51C': 1}
cnt = Counter(r['HRR_Mutation'] for r in base)
print(f'   sheet: {dict(cnt)}; {"same as Figure 1C" if dict(cnt) == fig1c else "DIFFERS from Figure 1C"}')

# 5 -------------------------------------------------------------------------------------------
obs('PSA50 response (post-treatment PSA at most half of baseline; "Undetectable" counted as 0). '
    'Published: 81.8% Cohort A, 73.7% Cohort B.')
for c in 'AB':
    k = n = 0
    for b, r in zip(base, resp):
        if b['Cohort'] != c:
            continue
        n += 1
        post = r['Post-Treatment PSA (ng/ml)']
        post = 0.0 if post == 'Undetectable' else float(post)
        pre = float(b['Baseline PSA'])
        k += pre > 0 and post <= 0.5 * pre
    print(f'   Cohort {c}: {k} of {n} = {100 * k / n:.1f}%')
print('   Patient 25 (Cohort B) has Baseline PSA 0 and post-treatment PSA 0.06, so its change is undefined; '
      'counting it as a responder gives 14 of 19 = 73.7%.')

# 6 -------------------------------------------------------------------------------------------
obs('Response at the last follow-up (Supplemental Table 1) vs Figure 1B, ORR and DCR (published: ORR 54.6% / '
    '42.1%, DCR 72.7% / 47.4%).')
fu = [k for k in resp[0] if 'Follow-up' in k]
for c in 'AB':
    last = Counter()
    for b, r in zip(base, resp):
        if b['Cohort'] == c:
            last[[r[k] for k in fu if r[k]][-1].split()[-1]] += 1
    n = sum(last.values())
    print(f'   Cohort {c}: {dict(sorted(last.items()))}; ORR {100 * (last["CR"] + last["PR"]) / n:.1f}%, '
          f'DCR {100 * (last["CR"] + last["PR"] + last["SD"]) / n:.1f}%')

# 7 -------------------------------------------------------------------------------------------
obs('Discussion: "two patients in our cohort achieved radiological CR criteria, although PSA levels were '
    'detectable but remained below 0.1, at 0.038 and 0.057, respectively."')
for b, r in zip(base, resp):
    ev = ' '.join(r[k] for k in fu)
    if 'CR' in ev.split():
        print(f'   patient {b["Patient ID"]} (Cohort {b["Cohort"]}): a CR evaluation; post-treatment PSA '
              f'{r["Post-Treatment PSA (ng/ml)"]}')
print(f'   0.057 appears in Supplemental Table 1: {"0.057" in [r["Post-Treatment PSA (ng/ml)"] for r in resp]}')

# 8 -------------------------------------------------------------------------------------------
obs('Baseline PSA cells printed as whole numbers (all other cells have one decimal).')
whole = [(b['Patient ID'], b['Baseline PSA']) for b in base if '.' not in b['Baseline PSA']]
print(f'   {len(whole)} cells: ' + ', '.join(f'patient {p}: {v}' for p, v in whole))
print(f'   smallest values: {", ".join(f"{v:g}" for v in sorted(psa)[:4])} (patient 25 prints 0; patient 22 prints 0.2)')

# 9 -------------------------------------------------------------------------------------------
fc = HERE / 'figure_comparison.csv'
if fc.exists():
    obs('Figure 1D (waterfall of PSA change from baseline) vs 100 x (post - baseline) / baseline from the tables '
        '(figure_comparison.csv, written by make_overlays.py).')
    for r in csv.DictReader(open(fc, encoding='utf-8')):
        print(f'   Cohort {r["cohort"]}: {r["bars_in_figure"]} bars, {r["finite_table_values"]} finite table values, '
              f'{r["pairs_within_tol"]} pairs within ±{r["tolerance_pct"]}% (largest difference {r["largest_abs_diff_pct"]}%)'
              + (f'; bar without a table value: {r["bars_without_table_value"]}' if r['bars_without_table_value'] else '')
              + (f'; table row without a finite change: {r["table_rows_without_finite_change"]}'
                 if r['table_rows_without_finite_change'] else ''))

print(f'\n{n_obs} observations.')
