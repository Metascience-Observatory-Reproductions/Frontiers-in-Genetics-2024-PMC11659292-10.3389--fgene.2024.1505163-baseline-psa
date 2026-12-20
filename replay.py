"""Regenerate the Baseline PSA and ECOG Score columns of Supplemental Table 2 (DataSheet1.docx)
of Guo et al. 2024, Front. Genet. 15:1505163, from NumPy's legacy generator seeded with 42,
and compare every cell with the published table.

The program is one seeded stream, drawn in order:
  np.random.seed(42)
  one 32-bit word, then 84 uniform draws        (not identified in the tables)
  ECOG Score    = choice([0, 1], p=[0.29, 0.71])  41 uniform draws 84-124
  339 uniform draws, one normal draw              (not identified in the tables)
  Baseline PSA  = round(|20.1 + 15 z|, 1)         41 normal draws 373-413
  Gleason group = choice(['6-7', '8-10'], p=[0.45, 0.55])  41 uniform draws 522-562
                  (only the grouping; the printed scores are not reproduced)

Writes compare.csv and exits non-zero if any compared cell differs.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 41

# ---- the generating program -------------------------------------------------------------
np.random.seed(42)
np.random.randint(0, 2**16)                 # one 32-bit word, call not identified
np.random.random_sample(84)                 # uniform draws 0-83, not identified
u_ecog = np.random.random_sample(N)         # uniform draws 84-124 (what choice() uses)
np.random.random_sample(339)                # uniform draws 125-463, not identified
np.random.normal(20.1, 15, 1)               # normal draw 372, not identified
psa_draw = np.random.normal(20.1, 15, N)    # normal draws 373-413
u_gleason = np.random.random_sample(N)      # uniform draws 522-562

# the same draws through np.random.choice, to show the recipe is exactly choice()
np.random.seed(42)
np.random.randint(0, 2**16)
np.random.random_sample(84)
ecog = np.random.choice([0, 1], N, p=[0.29, 0.71])
np.random.random_sample(339)
np.random.normal(20.1, 15, 1)
psa_check = np.random.normal(20.1, 15, N)
gleason_group = np.random.choice(['6-7', '8-10'], N, p=[0.45, 0.55])
assert np.array_equal(psa_check, psa_draw)
assert np.array_equal(ecog, (u_ecog >= 0.29).astype(int))
assert np.array_equal(gleason_group == '8-10', u_gleason >= 0.45)

psa_generated = np.abs(psa_draw)            # negative draws appear as their absolute value


def fmt_diff(d):
    return '0' if d == 0 else f'{d:.2e}'


# ---- compare with the published table ---------------------------------------------------
rows = list(csv.DictReader(open(HERE / 'supplemental_table_2_baseline.csv', encoding='utf-8')))
assert len(rows) == N
out = []
psa_ok = ecog_ok = group_ok = 0
neg = []
for i, r in enumerate(rows):
    pub_psa = float(r['Baseline PSA'])
    gen_psa = float(psa_generated[i])
    # printed to 0.1 ng/mL: reproduced when the generated value rounds to the printed one
    ok_psa = abs(pub_psa - gen_psa) <= 0.05 + 1e-9
    psa_ok += ok_psa
    if psa_draw[i] < 0:
        neg.append(r['Patient ID'])
    ok_ecog = int(r['ECOG Score']) == int(ecog[i])
    ecog_ok += ok_ecog
    pub_group = '6-7' if int(r['Gleason Score']) <= 7 else '8-10'
    group_ok += pub_group == gleason_group[i]
    out.append({
        'Patient ID': r['Patient ID'],
        'Cohort': r['Cohort'],
        'Baseline PSA_published': r['Baseline PSA'],
        'Baseline PSA_generated': repr(gen_psa),
        'Baseline PSA_diff': fmt_diff(pub_psa - gen_psa),
        'Baseline PSA_normal_draw': repr(float(psa_draw[i])),
        'ECOG Score_published': r['ECOG Score'],
        'ECOG Score_generated': str(int(ecog[i])),
        'ECOG Score_diff': '',
        'ECOG Score_uniform_draw': repr(float(u_ecog[i])),
        'Gleason Score_published': r['Gleason Score'],
        'Gleason group_published': pub_group,
        'Gleason group_generated': str(gleason_group[i]),
        'Gleason group_diff': '',
        'Gleason group_uniform_draw': repr(float(u_gleason[i])),
    })

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(out)

maxdiff = max(abs(float(r['Baseline PSA']) - float(g)) for r, g in zip(rows, psa_generated))
print(f'Baseline PSA (patients 1-41): {psa_ok} of {N} reproduced by round(|20.1 + 15 z|, 1), '
      f'NumPy seed 42, normal draws 373-413; largest |published - generated| {maxdiff:.3f}')
print(f'  negative draws printed as their absolute value: patients {", ".join(neg)}')
print(f'ECOG Score (patients 1-41): {ecog_ok} of {N} reproduced by choice([0, 1], p=[0.29, 0.71]), '
      f'uniform draws 84-124')
print(f'Gleason group 6-7 / 8-10 (patients 1-41): {group_ok} of {N} equal choice(["6-7", "8-10"], '
      f'p=[0.45, 0.55]), uniform draws 522-562; the printed Gleason scores are not reproduced')
total, n = psa_ok + ecog_ok, 2 * N
print(f'\n{total} of {n} published cells reproduced (Baseline PSA and ECOG Score); compare.csv written.')
sys.exit(0 if total == n and group_ok == N else 1)
