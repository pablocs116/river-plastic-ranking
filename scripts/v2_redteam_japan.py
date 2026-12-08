"""Red-team 3: is the calibration driven by Japan (39 of 64 observations)?

1. Country jackknife: drop each country, refit slope b.
2. Within-country slopes (countries with >= 3 obs), with log E range.
3. Variants: all / no Japan / Japan as one group (weights 1/n_country) / Japan collapsed
   to one aggregate observation (sum of obs vs sum of E).
For the uncorrected and the seasonal k=1 (Meijer factor) observations.
Output: results/v2/redteam_japan_{jackknife,within,variants}.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import LogLog, cluster_bootstrap, evaluate  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'


def boot(d, **kw):
    bt = cluster_bootstrap(LogLog('E_plastic_only', **kw), d, n_boot=1000)[:, 1]
    return np.percentile(bt, 2.5), np.percentile(bt, 97.5), (bt < 1).mean()


def main():
    d0 = load_obs()
    s = pd.read_csv(RES / 'redteam_seasonality_obs.csv').set_index('name')['season_factor']
    d1 = d0.copy()
    d1['obs_annual'] = d0['obs_annual'] / d0['name'].map(s)
    jk, wi, va = [], [], []
    for lab, d in [('uncorrected', d0), ('seasonal k=1', d1)]:
        b_all = LogLog('E_plastic_only').fit(d).coef_[1]
        for c, n in d['country'].value_counts().items():
            dd = d[d.country != c].reset_index(drop=True)
            jk.append(dict(obs=lab, dropped=c, n_dropped=n, b=LogLog('E_plastic_only').fit(dd).coef_[1],
                           delta_b=LogLog('E_plastic_only').fit(dd).coef_[1] - b_all))
        for c, g in d.groupby('country'):
            if len(g) >= 3:
                x, y = np.log10(g.E_plastic_only), np.log10(g.obs_annual)
                wi.append(dict(obs=lab, country=c, n=len(g), logE_min=x.min(), logE_max=x.max(),
                               logE_sd=x.std(), b_within=np.polyfit(x, y, 1)[0],
                               mean_resid_vs_global=(y - LogLog('E_plastic_only').fit(d).predict(g.reset_index(drop=True))).mean()))
        jp = d.country == 'JPN'
        agg = d[~jp].copy()
        j = d[jp]
        agg = pd.concat([agg, pd.DataFrame([dict(name='Japan (sum)', country='JPN', obs_annual=j.obs_annual.sum(),
                                                 E_plastic_only=j.E_plastic_only.sum())])], ignore_index=True)
        for vlab, dd, kw in [('all 64', d, {}), ('no Japan', d[~jp].reset_index(drop=True), {}),
                             ('Japan weighted as one', d, dict(weight='japan_one_group')),
                             ('Japan as one aggregate obs', agg, {})]:
            m = LogLog('E_plastic_only', **kw).fit(dd)
            lo, hi, p = boot(dd, **kw)
            rm = evaluate([LogLog('E_plastic_only', **kw)], dd, schemes=('loco',)).iloc[0]['rmse']
            va.append(dict(obs=lab, variant=vlab, n=len(dd), n_countries=dd.country.nunique(), a=m.coef_[0],
                           b=m.coef_[1], b_lo=lo, b_hi=hi, p_b_lt_1=p, rmse_loco=rm))
    pd.set_option('display.width', 220)
    for nm, t in [('jackknife', jk), ('within', wi), ('variants', va)]:
        t = pd.DataFrame(t)
        t.to_csv(RES / f'redteam_japan_{nm}.csv', index=False)
        print(f'\n== {nm} ==')
        print(t.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
