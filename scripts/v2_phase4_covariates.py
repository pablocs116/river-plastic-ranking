"""V2 Phase 4 -- test candidate covariates against the Phase 2 baseline.

Baseline: the v2 primary fit (src/v2/primary.py; seasonally corrected obs, precision weights;
LOCO RMSE 0.497, n=64). Results before 2026-12-08 used the unweighted, uncorrected fit (0.521).
Candidate: baseline + c * covariate, covariate aggregated per observation by summing
the per-outfall quantity over the observation's member outfalls, then transformed.

Acceptance (V2_PLAN Phase 4): LOCO RMSE not worse, Spearman holds, physically plausible
sign, Motagua residual shrinks, no new large outlier (|LOO resid| > 1 dex).

Usage:  .river-env/bin/python scripts/v2_phase4_covariates.py {landfill|seasonality|runoff}
Output: results/v2/phase4_<name>_cv.csv, results/v2/phase4_<name>_summary.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import LogLog, evaluate, oof_predictions  # noqa: E402
from src.v2.nb08_pipeline import build_outfall_predictors  # noqa: E402
from src.v2.primary import PRIMARY_MODEL, primary_obs  # noqa: E402

PROC = ROOT / 'data/processed/v2'
RES = ROOT / 'results/v2'

def _seasonality():
    fm = pd.read_csv(ROOT / 'data/processed/feature_matrix_v1.csv',
                     usecols=['precip_cv', 'precip_max_month_mm', 'precip_annual_mm'])
    out = pd.DataFrame({'seas_precip_cv': fm['precip_cv'],
                        'seas_maxmonth_frac': fm['precip_max_month_mm'] / fm['precip_annual_mm']})
    out.index.name = 'outfall_idx'
    return out


def _runoff():
    # 3.5: ERA5-Land 2015-2025 mean runoff, upstream area-weighted vs at the outfall pixel
    r = pd.read_csv(PROC / 'era5_runoff_outfalls.csv', index_col='outfall_idx')
    return pd.DataFrame({'rof_upstream': r['ro_up_mm_yr'], 'rof_pixel': r['ro_pixel_mm_yr'],
                         'rof_up_iav_cv': r['ro_up_cv_interannual']})


# name -> (per-outfall loader, column prefix, aggregation, transform, expected sign, primary column)
#   aggregation 'sum'  : extensive quantity, summed over an observation's outfalls
#   aggregation 'wmean': intensive quantity, E_plastic_only-weighted mean
CANDIDATES = {
    'landfill': (lambda: pd.read_csv(PROC / 'landfill_pressure_outfalls.csv', index_col='outfall_idx'),
                 'lf_km2_', 'sum', lambda v: np.log10(1 + 100 * v),  # log10(1 + hectares)
                 +1, 'lf_km2_s3_Linf'),
    # 4.2 proxy: monthly-climatology seasonality (ERA5 on disk is monthly, no daily data)
    'seasonality': (_seasonality, 'seas_', 'wmean', lambda v: v, +1, 'seas_precip_cv'),
    # 3.5: the CV transform is harmless for the iav column (log of a positive ratio)
    'runoff': (_runoff, 'rof_', 'wmean', lambda v: np.log10(np.clip(v, 1e-3, None)), +1, 'rof_upstream'),
}


def main(name):
    loader, prefix, agg, transform, sign, primary = CANDIDATES[name]
    P = build_outfall_predictors()
    cov = loader()
    cols = [c for c in cov.columns if c.startswith(prefix)]
    P = P.join(cov[cols])
    if agg == 'wmean':
        for c in cols:
            P[c] = P[c].fillna(P[c].median()) * P['E_plastic_only']
    d = primary_obs(predictors=P, sum_cols=tuple(cols))
    for c in cols:
        if agg == 'wmean':
            d[c] = d[c] / d['E_plastic_only']
        d['x_' + c] = transform(d[c])

    base = PRIMARY_MODEL()
    models = [base] + [PRIMARY_MODEL(extra=['x_' + c]) for c in cols]
    rows, cvs = [], []
    for dname, dd in [('all', d), ('no_kuantan', d[d.name != 'Kuantan'].reset_index(drop=True))]:
        t = evaluate(models, dd)
        t.insert(0, 'dataset', dname)
        cvs.append(t)
        y = np.log10(dd['obs_annual'].values)
        b_loo = y - oof_predictions(base, dd, 'loo')
        mot = dd.index[dd.name == 'Motagua'][0]
        for m in models:
            m.fit(dd)
            loo_res = y - oof_predictions(m, dd, 'loo')
            g = t[t.model == m.name]
            rows.append(dict(dataset=dname, covariate=m.extra[0][2:] if m.extra else 'baseline',
                             coef=m.coef_[2] if m.extra else np.nan,
                             rmse_loco=g.loc[g.scheme == 'loco', 'rmse'].iloc[0],
                             rmse_loo=g.loc[g.scheme == 'loo', 'rmse'].iloc[0],
                             spearman_loco=g.loc[g.scheme == 'loco', 'spearman'].iloc[0],
                             motagua_loo_resid=loo_res[mot],
                             n_outliers_gt1=int((np.abs(loo_res) > 1).sum()),
                             new_outliers=', '.join(dd.name[(np.abs(loo_res) > 1) & (np.abs(b_loo) <= 1)]),
                             n_obs_nonzero=int((dd[m.extra[0][2:]] > 0).sum()) if m.extra else np.nan))
    s = pd.DataFrame(rows)
    b = s[s.covariate == 'baseline'].set_index('dataset')
    s['pass_loco'] = s.apply(lambda r: r.rmse_loco <= b.loc[r.dataset, 'rmse_loco'] + 1e-9, axis=1)
    s['pass_sign'] = np.sign(s['coef']) == sign
    s['pass_motagua'] = s.apply(lambda r: abs(r.motagua_loo_resid) < abs(b.loc[r.dataset, 'motagua_loo_resid']), axis=1)
    s['pass_spearman'] = s.apply(lambda r: r.spearman_loco >= b.loc[r.dataset, 'spearman_loco'] - 0.01, axis=1)
    s['pass_outliers'] = s['new_outliers'] == ''
    s['accept'] = s[['pass_loco', 'pass_sign', 'pass_motagua', 'pass_spearman', 'pass_outliers']].all(axis=1)
    s['accept'] = s['accept'].astype(object)
    s.loc[s.covariate == 'baseline', 'accept'] = None
    RES.mkdir(parents=True, exist_ok=True)
    pd.concat(cvs).to_csv(RES / f'phase4_{name}_cv.csv', index=False)
    s.to_csv(RES / f'phase4_{name}_summary.csv', index=False)
    pd.set_option('display.width', 250)
    print(s.round(3).to_string(index=False))
    print(f'\nPRIMARY ({primary}):')
    print(s[s.covariate.isin(['baseline', primary])].round(3).to_string(index=False))
    if agg == 'sum':
        print('\nObservations with nonzero primary covariate:')
        print(d.loc[d[primary] > 0, ['name', 'country', primary]].round(3).to_string(index=False))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'landfill')
