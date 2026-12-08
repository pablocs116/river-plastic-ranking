"""Red-team 6: does "v2 lowers the global total" survive median -> mean conversion?

For each fit variant (from red-teams 1-5), global total of 10^(a + b log10 E_plastic_only) over all
outfalls, converted to an expected (mean) total with:
  - none (median, as in 5.1)
  - Duan smearing: mean(10^residual) over the fit's residuals (no distributional assumption)
  - log-normal: 10^(0.5 ln10 sigma^2) for sigma = 0.25, 0.4, LOCO RMSE.
The right sigma is the TRUE river-to-river scatter about the prediction, which excludes observation
noise; with stated obs noise ~0.64 dex (red-team 5) it is poorly identified, hence the bracket.
Also the top-1000 share (independent of a constant smearing factor).
Output: results/v2/redteam_totals.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import LogLog, evaluate  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'


def main():
    d0 = load_obs()
    sf = pd.read_csv(RES / 'redteam_seasonality_obs.csv').set_index('name')['season_factor']
    sig = pd.read_csv(RES / 'redteam_comparability_obs.csv').set_index('name')['sigma_obs']
    d1 = d0.copy()
    d1['obs_annual'] = d0['obs_annual'] / d0['name'].map(sf)
    d1['w_ivar'] = 1 / (0.4 ** 2 + d1['name'].map(sig) ** 2)
    r = pd.read_csv(ROOT / 'data/processed/v2/ranking_v2.csv', index_col='outfall_idx')
    E = r['E_plastic_only'].values
    lx = np.log10(E[E > 0])
    meijer = r['meijer_ton_yr'].sum()
    variants = [('as used in 5.1', d0, {}), ('seasonal k=1', d1, {}),
                ('seasonal k=1, Japan as one', d1, dict(weight='japan_one_group')),
                ('seasonal k=1, inverse-variance', d1, dict(weight='w_ivar'))]
    rows = []
    for lab, d, kw in variants:
        m = LogLog('E_plastic_only', **kw).fit(d)
        a, b = m.coef_[:2]
        pred = 10 ** (a + b * lx)
        res = np.log10(d.obs_annual.values) - m.predict(d)
        w = m._w(d)
        duan = np.average(10 ** res, weights=w)
        loco = evaluate([LogLog('E_plastic_only', **kw)], d, schemes=('loco',)).iloc[0]['rmse']
        tot = pred.sum()
        s = np.sort(pred)[::-1]
        row = dict(variant=lab, a=a, b=b, loco_rmse=loco, total_median_kt=tot / 1e3,
                   duan_factor=duan, total_duan_kt=tot * duan / 1e3)
        for key, sg in (('0.25', 0.25), ('0.40', 0.4), ('locoRMSE', loco)):
            row[f'total_lognorm_{key}_kt'] = tot * 10 ** (0.5 * np.log(10) * sg ** 2) / 1e3
        row['top1000_share'] = s[:1000].sum() / s.sum()
        row['meijer_total_kt'] = meijer / 1e3
        rows.append(row)
    f = pd.DataFrame(rows)
    f.to_csv(RES / 'redteam_totals.csv', index=False)
    pd.set_option('display.width', 250)
    print(f.round(3).to_string(index=False))
    print(f'\nMeijer top-1000 share: {np.sort(r.meijer_ton_yr.values)[::-1][:1000].sum() / meijer:.3f}')


if __name__ == '__main__':
    main()
