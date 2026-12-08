"""Why linear? LOCO comparison of the log-log line against flexible / ML models (v2 data).

Datasets: all 64 (primary weights) and the 25 measured observations (Japan model estimates removed,
red-team 8). Features: log10 E_plastic_only only, and + log10 upstream area, log10 discharge, dNL.
Models: log-log (primary), quadratic in log E, XGBoost (shallow, heavily regularised; 1 and 4 features),
k-nearest-neighbours (k=5), constant mean.  Also: share of global outfalls outside the training E range,
where tree models predict a flat constant.
Output: results/v2/ml_comparison.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsRegressor
from xgboost import XGBRegressor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import evaluate  # noqa: E402
from src.v2.primary import PRIMARY_MODEL, primary_obs  # noqa: E402


def feats(d, cols):
    out = {'logE': np.log10(d.E_plastic_only.values)}
    if 'upa' in cols:
        out['upa'] = np.log10(d.upland_km2.fillna(d.upland_km2.median()).clip(lower=1).values)
    if 'q' in cols:
        out['q'] = np.log10(d.discharge_cms.fillna(d.discharge_cms.median()).clip(lower=.01).values)
    if 'dnl' in cols:
        out['dnl'] = d.dNL.fillna(0).values
    return np.column_stack([out[c] for c in ['logE'] + [c for c in cols if c != 'logE']])


class Sk:
    def __init__(self, name, make, cols=('logE',), weighted=True):
        self.name, self.make, self.cols, self.weighted = name, make, cols, weighted

    def fit(self, d):
        self.m = self.make()
        kw = {'sample_weight': d.w_ivar.values} if self.weighted else {}
        self.m.fit(feats(d, self.cols), np.log10(d.obs_annual.values), **kw)
        return self

    def predict(self, d):
        return self.m.predict(feats(d, self.cols))


class Quad:
    name = 'quadratic in log E'

    def fit(self, d):
        x = np.log10(d.E_plastic_only.values)
        self.c = np.polyfit(x, np.log10(d.obs_annual.values), 2, w=np.sqrt(d.w_ivar.values))
        return self

    def predict(self, d):
        return np.polyval(self.c, np.log10(d.E_plastic_only.values))


class Mean:
    name = 'constant (mean)'

    def fit(self, d):
        self.v = np.average(np.log10(d.obs_annual.values), weights=d.w_ivar.values)
        return self

    def predict(self, d):
        return np.full(len(d), self.v)


def xgb():
    return XGBRegressor(n_estimators=200, max_depth=2, learning_rate=0.05, min_child_weight=3,
                        subsample=0.8, reg_lambda=5.0, random_state=0, n_jobs=1)


def main():
    d = primary_obs()
    meth = pd.read_csv(ROOT / 'data/reference/s3_obs_methods.csv').set_index('name')['method_class']
    sets = {'all 64': d, 'measured 25': d[d.name.map(meth) != 'model_estimate'].reset_index(drop=True)}
    lin = PRIMARY_MODEL(); lin.name = 'log-log line (primary)'
    models = [lin, Quad(), Mean(),
              Sk('XGBoost, log E', xgb), Sk('XGBoost, log E + area + discharge + dNL', xgb, ('logE', 'upa', 'q', 'dnl')),
              Sk('kNN (k=5), log E', lambda: KNeighborsRegressor(5), weighted=False)]
    rows = []
    for lab, dd in sets.items():
        r = pd.concat([evaluate([m], dd, schemes=('loco',) if isinstance(m, Mean) else ('insample', 'loco'))
                       for m in models])
        r['dataset'] = lab
        rows.append(r)
    f = pd.concat(rows)
    piv = f.pivot_table(index=['dataset', 'model'], columns='scheme', values=['rmse', 'spearman'])
    piv.columns = [f'{a}_{b}' for a, b in piv.columns]
    piv = piv[['rmse_insample', 'rmse_loco', 'spearman_loco']].round(3)
    piv.to_csv(ROOT / 'results/v2/ml_comparison.csv')
    print(piv.sort_values(['dataset', 'rmse_loco']).to_string())
    rk = pd.read_csv(ROOT / 'data/processed/v2/ranking_v2.csv')
    E = rk.E_plastic_only[rk.E_plastic_only > 0]
    for lab, dd in sets.items():
        lo, hi = dd.E_plastic_only.min(), dd.E_plastic_only.max()
        print(f'{lab}: training E range {lo:.1f}-{hi:.0f} t/yr; outfalls below {(E < lo).mean():.1%}, above {(E > hi).mean():.2%} '
              f'(share of Meijer emission above: {rk.meijer_ton_yr[rk.E_plastic_only > hi].sum() / rk.meijer_ton_yr.sum():.1%})')


if __name__ == '__main__':
    main()
