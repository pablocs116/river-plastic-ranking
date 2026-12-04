"""V2 Phase 1.4/1.5 -- re-fit the notebook-08 calibration on location-matched observations.

Model (notebook 08):  log10(obs) = a + b*log10(E) + c*dNL
  E   = Meijer emission after v1 data fixes x WaW 3.0 plastic ratio (E_corrected)
  dNL = within-country nightlight deviation
River sites use their matched outfall. Prefectures use the sum of E over their
outfalls and the E-weighted mean dNL.

Scenarios
  v1_published        v1 value-based match, v1 units (ANNUAL rows x12)  -> should reproduce nb08
  fixed_match_v1units location match, v1 units                          -> isolates the matching fix
  v2                  location match, corrected units (ANNUAL rows t/yr) -> the corrected result
  v2 variants         predictor ablations (raw Meijer; plastic correction only),
                      no Kuantan / n_months-weighted / drop low-confidence / no Japan

Outputs (results/v2/): phase1_calibration_comparison.csv, phase1_loo_residuals.csv,
phase1_month_coverage.csv, phase1_s3_plain_calibration.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.meijer_s3 import load_s3_table  # noqa: E402
from src.v2.nb08_pipeline import build_outfall_predictors  # noqa: E402

PROC = ROOT / 'data/processed'
RES = ROOT / 'results/v2'


def ols(y, X, w=None):
    """Weighted OLS with intercept column already in X. Returns coef, se, p, r2."""
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    sw = np.sqrt(w)
    coef, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    res = y - X @ coef
    dof = len(y) - X.shape[1]
    s2 = np.sum(w * res ** 2) / dof
    cov = s2 * np.linalg.inv((X * w[:, None]).T @ X)
    se = np.sqrt(np.diag(cov))
    p = 2 * stats.t.sf(np.abs(coef / se), dof)
    ybar = np.average(y, weights=w)
    r2 = 1 - np.sum(w * res ** 2) / np.sum(w * (y - ybar) ** 2)
    return coef, se, p, r2


def loo(y, X, w=None):
    """Leave-one-out predictions."""
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    pred = np.empty(len(y))
    for i in range(len(y)):
        k = np.arange(len(y)) != i
        coef, *_ = ols(y[k], X[k], w[k])
        pred[i] = X[i] @ coef
    return pred


def fit_scenario(name, d, w=None):
    """d: columns name, country, obs_annual, E, dNL."""
    d = d[(d['E'] > 0) & d['E'].notna()].reset_index(drop=True)
    y = np.log10(d['obs_annual'].values)
    x = np.log10(d['E'].values)
    ww = None if w is None else d[w].values
    Xb = np.column_stack([np.ones(len(y)), x])
    Xn = np.column_stack([Xb, d['dNL'].values])
    cb, seb, pb, r2b = ols(y, Xb, ww)
    cn, sen, pn, r2n = ols(y, Xn, ww)
    lb, ln = loo(y, Xb, ww), loo(y, Xn, ww)
    row = dict(scenario=name, n=len(y), n_jpn=int((d['country'] == 'JPN').sum()),
               base_intercept=cb[0], base_slope=cb[1], base_slope_se=seb[1], base_r2=r2b,
               base_loo_rmse=np.sqrt(np.mean((y - lb) ** 2)),
               nl_intercept=cn[0], nl_slope=cn[1], nl_coef=cn[2], nl_coef_se=sen[2], nl_coef_p=pn[2],
               nl_r2=r2n, delta_r2=r2n - r2b, nl_loo_rmse=np.sqrt(np.mean((y - ln) ** 2)),
               spearman=stats.spearmanr(x, y).statistic)
    resid = pd.DataFrame(dict(scenario=name, name=d['name'], country=d['country'], log_obs=y, log_E=x,
                              dNL=d['dNL'], loo_pred_base=lb, loo_pred_nl=ln,
                              loo_resid_base=y - lb, loo_resid_nl=y - ln))
    return row, resid


def main():
    P = build_outfall_predictors()

    # ---- v1 published: KD-tree on the v1 (value-matched) coordinates, as nb08 cell 10 ----
    old = pd.read_csv(PROC / 'observed_flux_matched_S3.csv')
    _, idx = cKDTree(P[['lon', 'lat']].values).query(old[['lon', 'lat']].values)
    v1 = old[['name', 'country', 'obs_annual']].assign(E=P['E_corrected'].values[idx],
                                                       dNL=P['nl_deviation'].values[idx])

    # ---- location match: aggregate predictors per observation ----
    match = pd.read_csv(PROC / 'v2/observed_flux_matched_v2.csv')
    mem = pd.read_csv(PROC / 'v2/observed_flux_members_v2.csv')
    mem = mem.join(P[['E_corrected', 'E_raw', 'E_plastic_only', 'nl_deviation', 'hi_fix_applied']], on='outfall_idx')
    mem['w_nl'] = mem['E_corrected'] * mem['nl_deviation']
    agg = mem.groupby('name').agg(E=('E_corrected', 'sum'), E_raw=('E_raw', 'sum'),
                                  E_plastic_only=('E_plastic_only', 'sum'), wnl=('w_nl', 'sum'),
                                  nl_mean=('nl_deviation', 'mean'), hi_fix=('hi_fix_applied', 'any'))
    agg['dNL'] = np.where(agg['E'] > 0, agg['wnl'] / agg['E'].where(agg['E'] > 0), agg['nl_mean'])
    base = match.join(agg[['E', 'E_raw', 'E_plastic_only', 'dNL', 'hi_fix']], on='name')
    base = base[base['match_method'] != 'not_matchable']

    s3_v1 = load_s3_table('t/month').set_index('name')['obs_annual']
    fixed_v1u = base.assign(obs_annual=base['name'].map(s3_v1))
    v2 = base.copy()
    v2['w_months'] = v2['n_months'] / 12

    scen = [
        ('v1_published', v1, None),
        ('fixed_match_v1units', fixed_v1u, None),
        ('v2', v2, None),
        ('v2_pred_raw_meijer', v2.assign(E=v2['E_raw']), None),
        ('v2_pred_plastic_only', v2.assign(E=v2['E_plastic_only']), None),
        ('v2_no_kuantan', v2[v2.name != 'Kuantan'], None),
        ('v2_weighted_n_months', v2, 'w_months'),
        ('v2_high_medium_conf', v2[v2.match_confidence.isin(['high', 'medium'])], None),
        ('v2_no_japan', v2[v2.country != 'JPN'], None),
        ('v2_japan_only', v2[v2.country == 'JPN'], None),
    ]
    rows, resids = [], []
    for name, d, w in scen:
        r, e = fit_scenario(name, d, w)
        rows.append(r)
        resids.append(e)
    comp = pd.DataFrame(rows)

    # ---- plain calibration on the S3 table itself (independent of matching) ----
    plain = []
    for units in ('t/month', 't/yr'):
        t = load_s3_table(units)
        for subset, tt in [('all', t), ('no_kuantan', t[t.name != 'Kuantan']), ('no_japan', t[t.country != 'JPN'])]:
            lr = stats.linregress(np.log10(tt.model_annual), np.log10(tt.obs_annual))
            plain.append(dict(annual_rows_units=units, subset=subset, n=len(tt), slope=lr.slope,
                              slope_se=lr.stderr, intercept=lr.intercept, r2=lr.rvalue ** 2))
    plain = pd.DataFrame(plain)

    # ---- 1.5 month coverage ----
    cov = match[['name', 'country', 's3_group', 'n_months', 'match_confidence']].copy()
    cov['quality_weight'] = cov['n_months'] / 12
    cov['flag'] = ''
    cov.loc[cov.n_months == 1, 'flag'] = 'single month: candidate for down-weighting'
    cov.loc[cov.name == 'Kuantan', 'flag'] = 'single month AND largest |LOO residual| (v2): exclude or down-weight'
    cov.loc[cov.name == 'Motagua', 'flag'] = '7 months annualised; likely misses rainy-season peak'

    RES.mkdir(parents=True, exist_ok=True)
    comp.to_csv(RES / 'phase1_calibration_comparison.csv', index=False)
    pd.concat(resids).to_csv(RES / 'phase1_loo_residuals.csv', index=False)
    cov.to_csv(RES / 'phase1_month_coverage.csv', index=False)
    plain.to_csv(RES / 'phase1_s3_plain_calibration.csv', index=False)

    pd.set_option('display.width', 250)
    print('PLAIN CALIBRATION ON S3 (obs vs S3 model):')
    print(plain.round(3).to_string(index=False), '\n')
    print('NOTEBOOK-08 MODEL: old vs new')
    cols = ['scenario', 'n', 'n_jpn', 'base_slope', 'base_r2', 'base_loo_rmse', 'nl_slope', 'nl_coef',
            'nl_coef_se', 'nl_coef_p', 'nl_r2', 'delta_r2', 'nl_loo_rmse', 'spearman']
    print(comp[cols].round(4).to_string(index=False), '\n')
    r = pd.concat(resids)
    r = r[r.scenario == 'v2'].assign(a=lambda x: x.loo_resid_base.abs()).nlargest(10, 'a')
    hi = v2[v2.hi_fix]
    print(f'High-income 50%->3% fix hits {len(hi)} observed sites: {", ".join(hi.name)}')
    print('  mean log10(obs/E) on those sites: with fix '
          f'{np.mean(np.log10(hi.obs_annual / hi.E)):+.2f}, plastic-only {np.mean(np.log10(hi.obs_annual / hi.E_plastic_only)):+.2f}\n')
    print('v2 largest LOO residuals (log10 obs - pred, base model):')
    print(r[['name', 'country', 'log_obs', 'log_E', 'dNL', 'loo_resid_base', 'loo_resid_nl']].round(2).to_string(index=False))


if __name__ == '__main__':
    main()
