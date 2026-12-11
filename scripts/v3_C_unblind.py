"""V3 Workstream C, unblinded tests U1 and U2 (pre-registration section 7). Run only after the rule is frozen.

U1 mass snapshot/partial rows: log10(obs/Meijer) by coverage, under C0 (no seasonal factor), C1 (frozen rule = current
   pipeline), C2 (k from validation), C3 (C1 + design bias), with sigma_A reported.
U2 item units: Spearman(items, Meijer) for raw items/day vs annualised items/yr (C0/C1/C2/C3), and the SD of
   log10(items/Meijer) (scale-free; its mean is NOT reported, so nothing here can inform Workstream B's item mass).
Output: data/reference/v3/annualisation_unblind_U1.csv, _U2.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'


def spearman(a, b):
    return float(pd.Series(a).rank().corr(pd.Series(b).rank()))


def main():
    a = pd.read_csv(REF / 'annualised_C.csv')
    rule = pd.read_csv(REF / 'annualisation_rule.csv').set_index('design')
    sc = pd.read_csv(REF / 'annualisation_scores.csv')
    b3 = sc[sc.family == 'C1'].set_index('design').bias  # C3 shift = minus the C1 median bias per design (all groups)
    k2 = 0.05
    m = pd.read_csv(REF / 'site_matches.csv', usecols=['obs_id', 'meijer_ton_yr'])
    q = pd.read_csv(REF / 'observations_qc.csv', usecols=['obs_id', 'model_test', 'plastic_t_yr'])
    d = a.merge(m, on='obs_id', how='left').merge(q, on='obs_id', how='left', suffixes=('', '_q'))
    S = d.S_era5
    fac = {'C0': 1.0, 'C1': 1 / S, 'C2': 1 / S ** k2, 'C3': 1 / S * 10 ** (-d.design.map(b3).fillna(0))}
    pd.set_option('display.width', 200)

    # U1
    mm = d[(d.quantity == 'mass') & (d.model_test == 'y') & (d.meijer_ton_yr > 0)].copy()
    rows = []
    for f, x in fac.items():
        lr = np.log10(mm.plastic_t_yr * (x[mm.index] if not np.isscalar(x) else x) / mm.meijer_ton_yr)
        u = lr.groupby(mm.analysis_unit).median()
        rows.append(dict(family=f, n_obs=len(lr), n_units=len(u), median_log_ratio=u.median(), mean_log_ratio=u.mean(),
                         sd=u.std()))
    u1 = pd.DataFrame(rows)
    print('U1 mass snapshot/partial rows in the model test, log10(obs/Meijer) per unit:\n' + u1.round(3).to_string(index=False))
    print(f'  median sigma_A added: {mm.sigma_A.median():.2f} dex; sigma_obs {mm.sigma_obs_dex.median():.2f} -> {mm.sigma_obs_C.median():.2f}')
    per = mm.assign(lr_C1=np.log10(mm.plastic_t_yr / mm.S_era5 / mm.meijer_ton_yr))
    print(per[['obs_id', 'design', 'S_era5', 'lr_C1']].round(2).to_string(index=False))

    # U2
    it = d[(d.quantity == 'items') & d.match_status.isin(['ok', 'ok_multi']) & (d.meijer_ton_yr > 0)
           & d.items_per_day.notna() & (d.event_targeted == 'n')].copy()
    rows = []
    for label, sub in [('all', it), ('no lower bounds', it[it.lower_bound_C == 'n']), ('no tidal', it[it.tidal_flag == 'n'])]:
        for f, x in [('raw items/day', 1.0)] + list(fac.items()):
            v = sub.items_per_day * (x[sub.index] if not np.isscalar(x) else x)
            ok = v > 0
            lu = np.log10(v[ok]).groupby(sub.analysis_unit[ok]).median()
            lm = np.log10(sub.meijer_ton_yr[ok]).groupby(sub.analysis_unit[ok]).median()
            rows.append(dict(subset=label, family=f, n_units=len(lu), spearman=spearman(lu, lm),
                             sd_log_ratio=float((lu - lm).std()), pearson_log=float(np.corrcoef(lu, lm)[0, 1])))
    u2 = pd.DataFrame(rows)
    print('\nU2 item units (scale-free):\n' + u2.round(3).to_string(index=False))
    u1.to_csv(REF / 'annualisation_unblind_U1.csv', index=False)
    u2.to_csv(REF / 'annualisation_unblind_U2.csv', index=False)


if __name__ == '__main__':
    main()
