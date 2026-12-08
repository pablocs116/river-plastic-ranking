"""V2 Phase 3.2 -- effect of the Natural Earth 10m country assignment vs v1.

v1: feature-matrix country + nearest 110m polygon within 50 km (1,944 outfalls left
without a country; France coded -99). ne10m: src/v2/geo.py (2 left unassigned), with
WaW 3.0 plastic % re-derived per ISO3 (see src/v2/nb08_pipeline.py).

Outputs: results/v2/phase3_countries_cv.csv (Phase 2 CV, both assignments) and
results/v2/phase3_countries_totals.csv (E_plastic_only per country, both assignments).
Run:  .river-env/bin/python scripts/v2_phase3_countries.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import LogLog, evaluate  # noqa: E402
from src.v2.nb08_pipeline import build_outfall_predictors  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'


def main():
    P = {m: build_outfall_predictors(m) for m in ('v1', 'ne10m')}
    v1, ne = P['v1'], P['ne10m']
    diff = v1.country_iso.fillna('-') != ne.country_iso.fillna('-')
    print(f'outfalls without country: v1 {v1.country_iso.isna().sum():,}, ne10m {ne.country_iso.isna().sum():,}')
    print(f'outfalls changing country: {diff.sum():,} ({v1.E_raw[diff].sum() / v1.E_raw.sum():.1%} of Meijer emission)')

    tabs = []
    for m, p in P.items():
        d = load_obs(predictors=p)
        for dn, dd in [('all', d), ('no_kuantan', d[d.name != 'Kuantan'].reset_index(drop=True))]:
            t = evaluate([LogLog('E_plastic_only'), LogLog('E_plastic_only', extra=['dNL']), LogLog('E_raw')], dd)
            t.insert(0, 'countries', m)
            t.insert(1, 'dataset', dn)
            tabs.append(t)
    cv = pd.concat(tabs, ignore_index=True)
    RES.mkdir(parents=True, exist_ok=True)
    cv.to_csv(RES / 'phase3_countries_cv.csv', index=False)
    pd.set_option('display.width', 200)
    print(cv[cv.scheme.isin(['loco', 'loo'])].pivot_table(
        index=['dataset', 'predictor', 'model'], columns=['scheme', 'countries'],
        values=['rmse', 'spearman']).round(3).to_string())

    t = pd.DataFrame({k: p.groupby(p.country_iso.fillna('(none)')).E_plastic_only.sum()
                      for k, p in P.items()}).fillna(0)
    t['diff'] = t['ne10m'] - t['v1']
    t['rank_v1'] = t['v1'].rank(ascending=False, method='min').astype(int)
    t['rank_ne10m'] = t['ne10m'].rank(ascending=False, method='min').astype(int)
    t.index.name = 'country_iso'
    t.sort_values('ne10m', ascending=False).to_csv(RES / 'phase3_countries_totals.csv')
    print('\nlargest country changes (E_plastic_only, t/yr):')
    print(t.reindex(t['diff'].abs().sort_values(ascending=False).index).head(15).round(0).to_string())


if __name__ == '__main__':
    main()
