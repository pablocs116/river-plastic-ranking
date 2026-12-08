"""Red-team 8: what was actually measured? Fits by measurement method (data/reference/s3_obs_methods.csv).

Classes: model_estimate (Japan, Nihei 2020: microplastic regression x literature MacP/MicP ratio x
modelled discharge -- not a macroplastic measurement), surface_visual, surface_net, collection_surface
(barges, trash wheel), multi_compartment (surface + water column + bed), unknown.
Output: results/v2/redteam_methods_{fits,groups}.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import cluster_bootstrap, evaluate  # noqa: E402
from src.v2.primary import PRIMARY_MODEL, primary_obs  # noqa: E402

RES = ROOT / 'results/v2'


def fit_row(label, d):
    m = PRIMARY_MODEL().fit(d)
    bt = cluster_bootstrap(PRIMARY_MODEL(), d, n_boot=2000)[:, 1]
    loco = evaluate([PRIMARY_MODEL()], d, schemes=('loco',)).iloc[0]['rmse'] if d.country.nunique() > 2 else np.nan
    return dict(subset=label, n=len(d), n_countries=d.country.nunique(), a=m.coef_[0], b=m.coef_[1],
                b_lo=np.percentile(bt, 2.5), b_hi=np.percentile(bt, 97.5), p_b_lt_1=(bt < 1).mean(),
                loco_rmse=loco, log10E_range=np.ptp(np.log10(d.E_plastic_only)))


def main():
    d = primary_obs()
    meth = pd.read_csv(ROOT / 'data/reference/s3_obs_methods.csv').set_index('name')['method_class']
    d['method_class'] = d['name'].map(meth)
    meas = d[d.method_class != 'model_estimate'].reset_index(drop=True)
    surf = d[d.method_class.isin(['surface_visual', 'surface_net'])].reset_index(drop=True)
    fits = pd.DataFrame([fit_row('all 64 (primary)', d),
                         fit_row('measured only (no Japan model estimates)', meas),
                         fit_row('measured, excl. unknown method', meas[meas.method_class != 'unknown'].reset_index(drop=True)),
                         fit_row('surface visual/net only', surf)])
    jp = d[d.method_class == 'model_estimate']
    mj = np.polyfit(np.log10(jp.E_plastic_only), np.log10(jp.obs_annual), 1)
    m = PRIMARY_MODEL().fit(meas)
    meas['resid'] = np.log10(meas.obs_annual) - m.predict(meas)
    d['resid_primary'] = np.log10(d.obs_annual) - PRIMARY_MODEL().fit(d).predict(d)
    g = d.groupby('method_class').agg(n=('name', 'size'), countries=('country', 'nunique'),
                                      logE_median=('E_plastic_only', lambda x: np.log10(x).median()),
                                      resid_primary_mean=('resid_primary', 'mean'))
    g['resid_measured_fit_mean'] = meas.groupby('method_class')['resid'].mean()
    fits.to_csv(RES / 'redteam_methods_fits.csv', index=False)
    g.to_csv(RES / 'redteam_methods_groups.csv')
    pd.set_option('display.width', 220)
    print(fits.round(3).to_string(index=False))
    print(f'\nJapan model estimates vs Meijer (OLS within Japan): b = {mj[0]:.2f}')
    print('\n', g.round(2).to_string())


if __name__ == '__main__':
    main()
