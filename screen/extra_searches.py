"""Search for categorical columns of Supplemental Table 2 that np.random.choice(categories, p=...)
could have drawn from NumPy seed 42.

choice() with probabilities maps each uniform draw u to the category whose cumulative-probability
interval contains u. So a column drawn that way splits perfectly when its 41 patients are sorted by
their uniform draws: each category occupies one run. This script slides a 41-draw window over the
first 3,900 uniform draws of two streams (seed 42, and seed 42 after one 32-bit word, the alignment
of the Baseline PSA match) and reports every window where a column splits into no more runs than
it has categories. Columns: ECOG Score, Gleason score (5 values, and grouped 6-7 / 8-10, the grouping
Table 1 reports), Cohort, Metastasis Site, HRR_Mutation.

Also: the choice() probability intervals, the best fit of the Gleason scores, within-group
splits of the scores, and the Baseline PSA constants that reproduce the column.

Run from the repository root: python screen/extra_searches.py
"""

import csv
from math import comb
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / 'supplemental_table_2_baseline.csv', encoding='utf-8')))
N = len(rows)
cols = {
    'ECOG Score': [r['ECOG Score'] for r in rows],
    'Gleason Score': [r['Gleason Score'] for r in rows],
    'Gleason group 6-7 / 8-10': ['6-7' if int(r['Gleason Score']) <= 7 else '8-10' for r in rows],
    'Cohort': [r['Cohort'] for r in rows],
    'Metastasis Site': [r['Metastasis Site'].replace(' ', '') for r in rows],
    'HRR_Mutation': [r['HRR_Mutation'] for r in rows],
}
STARTS = 3900
streams = {}
rs = np.random.RandomState(42)
streams['seed 42'] = rs.random_sample(STARTS + N)
rs = np.random.RandomState(42)
rs.randint(0, 2**16)
streams['seed 42 after one 32-bit word'] = rs.random_sample(STARTS + N)

windows = 0
for sname, u in streams.items():
    for name, y in cols.items():
        k = len(set(y))
        for s in range(STARTS):
            windows += 1
            order = np.argsort(u[s:s + N], kind='stable')
            lab = [y[i] for i in order]
            runs = 1 + sum(lab[i] != lab[i - 1] for i in range(1, N))
            if runs <= k:
                print(f'{name}: perfect split, {sname}, uniform draws {s}-{s + N - 1}')
print(f'{windows} windows tested ({len(streams)} streams x {len(cols)} columns x {STARTS} start positions)')

# chance that a random window splits a two-category column perfectly (either order of categories)
for name in ('ECOG Score', 'Gleason group 6-7 / 8-10'):
    m = sum(v == sorted(set(cols[name]))[0] for v in cols[name])
    p = 2 / comb(N, m)
    print(f'{name}: {m} vs {N - m}; chance of a perfect split in one window {p:.1e}; '
          f'expected by chance over the {STARTS * len(streams)} windows of this column: {p * STARTS * len(streams):.1e}')


# ---- the stream of the match: seed 42, one 32-bit word, then uniform draws ---------------------
u = streams['seed 42 after one 32-bit word']
ecog = np.array([int(v) for v in cols['ECOG Score']])
gl = np.array([int(r['Gleason Score']) for r in rows])
u_ecog, u_gl = u[84:84 + N], u[522:522 + N]
print(f'\nECOG: choice([0, 1], p=[p0, 1 - p0]) gives the published column for p0 in '
      f'({u_ecog[ecog == 0].max():.4f}, {u_ecog[ecog == 1].min():.4f}]')
low = gl <= 7
print(f'Gleason group: choice(["6-7", "8-10"], p=[p0, 1 - p0]) gives the published grouping for p0 in '
      f'({u_gl[low].max():.4f}, {u_gl[~low].min():.4f}]')

# Gleason scores themselves: best agreement of any step function of u_gl (any order of the 5 scores)
from itertools import permutations
lab = gl[np.argsort(u_gl)]
best = 0
for perm in permutations([6, 7, 8, 9, 10]):
    dp = np.zeros(5)
    for v in lab:
        run, new = -1, np.zeros(5)
        for k in range(5):
            run = max(run, dp[k])
            new[k] = run + (v == perm[k])
        dp = new
    best = max(best, int(dp.max()))
print(f'Gleason Score: a step function of uniform draws 522-562 matches at most {best} of {N} printed scores')

# Within-group scores: perfect splits of 6 vs 7 (17 patients) and 8 / 9 / 10 (24 patients) on any
# window of the group's own length, or on the group's patients within a 41-draw window
for name, m in (('6 vs 7', low), ('8 / 9 / 10', ~low)):
    y = gl[m]
    k, hits = len(set(y)), []
    for s in range(STARTS):
        for x in (u[s:s + m.sum()], u[s:s + N][m]):
            lab = y[np.argsort(x, kind='stable')]
            if 1 + np.count_nonzero(lab[1:] != lab[:-1]) <= k:
                hits.append(s)
    counts = [int((y == v).sum()) for v in sorted(set(y))]
    multinomial = comb(int(m.sum()), counts[0]) * (comb(int(m.sum()) - counts[0], counts[1]) if k == 3 else 1)
    orders = 2 if k == 2 else 6
    expected = 2 * STARTS * orders / multinomial     # two window types per start
    print(f'Gleason {name} within its group ({m.sum()} patients, counts {counts}): perfect splits at window starts '
          f'{hits if hits else "none"}; about {expected:.1f} expected by chance')

# Baseline PSA: which constants a, b (0.01 grid) reproduce all 41 printed values as round(|a + b z|, 1)
rs = np.random.RandomState(42)
rs.randint(0, 2**16)
z = rs.standard_normal(414)[373:]
psa = np.array([float(r['Baseline PSA']) for r in rows])
ok = [(float(a), float(b)) for a in np.round(np.arange(19.0, 21.01, 0.01), 2) for b in np.round(np.arange(14.0, 16.01, 0.01), 2)
      if np.all(np.abs(np.abs(a + b * z) - psa) <= 0.05 + 1e-9)]
print(f'Baseline PSA: constants (a, b) on a 0.01 grid over a 19-21, b 14-16 that reproduce all 41 values: {ok}')
