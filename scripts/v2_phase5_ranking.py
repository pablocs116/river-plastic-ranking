"""V2 Phase 5.1 -- final v2 ranking of all Meijer outfalls, with uncertainty.

Model: the v2 primary calibration (src/v2/primary.py, adopted after red-teams 1-6):
log10(F) = a + b log10(E_plastic_only), weighted by stated observational precision, on the 64
location-matched observations with partial-year campaigns seasonally corrected;
E_plastic_only = Meijer 2021 x WaW 3.0 plastic ratio, NE-10m countries (3.2).
Sensitivity fit: Japan weighted as one group (totals and shares in the summary).
Parallel scenario 'measured only' (v2m_* columns, m_* summary rows): same model without the 39
Japanese values, which are model estimates, not measurements (red-team 8). Applied per outfall (the fit is on observation
units that are sums of outfalls; same simplification as Meijer and v1).

Uncertainty
- ci_lo/ci_hi: 95 % CI from a country-cluster bootstrap of (a, b) -- calibration uncertainty.
- pi_lo/pi_hi: 95 % prediction interval for one river: bootstrap (a, b) + residual
  N(0, sigma), sigma = LOCO RMSE of the primary fit (out-of-country error).
- rank_lo/rank_hi: 95 % interval of the rank under the same Monte Carlo (residuals drawn
  independently per outfall). Because b > 0 the point ranking equals the ranking of
  E_plastic_only; only residual scatter moves ranks.
Estimates are medians (no log-normal smearing), like Meijer and v1. Expected (mean) totals
need a smearing factor that is not identified (red-team 6); the summary gives the Duan and
LOCO-RMSE log-normal versions as a bracket.

Outputs: data/processed/v2/ranking_v2.csv (row order = Meijer outfalls),
results/v2/phase5_ranking_{summary,countries,top50}.csv
Run:  .river-env/bin/python scripts/v2_phase5_ranking.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import cluster_bootstrap, evaluate  # noqa: E402
from src.v2.geo import outfall_admin  # noqa: E402
from src.v2.nb08_pipeline import build_outfall_predictors  # noqa: E402
from src.v2.primary import PRIMARY_MODEL, SENSITIVITY_MODEL, measured_only, primary_obs  # noqa: E402

OUT = ROOT / 'data/processed/v2'
RES = ROOT / 'results/v2'
N_MC = 1000
SEED = 42


def main():
    P = build_outfall_predictors()
    d = primary_obs(predictors=P)
    model = PRIMARY_MODEL().fit(d)
    a, b = model.coef_
    cv = evaluate([PRIMARY_MODEL()], d, schemes=('loco',))
    sigma = float(cv['rmse'].iloc[0])
    boot = cluster_bootstrap(PRIMARY_MODEL(), d)
    print(f'fit: a={a:.3f} b={b:.3f}  (n={len(d)}); LOCO RMSE {sigma:.3f} dex; '
          f'bootstrap b 95% [{np.percentile(boot[:, 1], 2.5):.2f}, {np.percentile(boot[:, 1], 97.5):.2f}]')

    E = P['E_plastic_only'].values
    pos = E > 0
    lx = np.log10(np.where(pos, E, 1.0))
    est = np.where(pos, 10 ** (a + b * lx), 0.0)

    # calibration CI: all bootstrap curves (cheap: n_boot x n_outfall in chunks)
    lo, hi = np.zeros_like(est), np.zeros_like(est)
    tot_boot = boot[:, :1] + boot[:, 1:2] * lx[pos][None, :]  # (n_boot, n_pos) log10
    lo[pos], hi[pos] = 10 ** np.percentile(tot_boot, [2.5, 97.5], axis=0)
    totals_boot = (10 ** tot_boot).sum(1)

    # prediction intervals and rank intervals by Monte Carlo
    rng = np.random.default_rng(SEED)
    pick = rng.integers(0, len(boot), N_MC)
    npos = pos.sum()
    sims = np.empty((N_MC, npos), np.float32)
    ranks = np.empty((N_MC, npos), np.int32)
    for k, j in enumerate(pick):
        s = boot[j, 0] + boot[j, 1] * lx[pos] + rng.normal(0, sigma, npos)
        sims[k] = s
        r = np.empty(npos, np.int32)
        r[np.argsort(-s)] = np.arange(1, npos + 1)
        ranks[k] = r
    pi_lo, pi_hi = np.zeros_like(est), np.zeros_like(est)
    pi_lo[pos], pi_hi[pos] = 10 ** np.percentile(sims, [2.5, 97.5], axis=0)
    rank_lo = np.full(len(est), np.nan)
    rank_hi = np.full(len(est), np.nan)
    rank_lo[pos], rank_hi[pos] = np.percentile(ranks, [2.5, 97.5], axis=0)
    del sims, ranks

    # ---- parallel scenario: measured observations only
    dm = measured_only(d)
    mm = PRIMARY_MODEL().fit(dm)
    am, bm = mm.coef_
    sig_m = float(evaluate([PRIMARY_MODEL()], dm, schemes=('loco',))['rmse'].iloc[0])
    boot_m = cluster_bootstrap(PRIMARY_MODEL(), dm)
    est_m = np.where(pos, 10 ** (am + bm * lx), 0.0)
    lm = boot_m[:, :1] + boot_m[:, 1:2] * lx[pos][None, :]
    m_lo, m_hi = np.zeros_like(est), np.zeros_like(est)
    m_lo[pos], m_hi[pos] = 10 ** np.percentile(lm, [2.5, 97.5], axis=0)
    totals_boot_m = (10 ** lm).sum(1)
    del lm
    sims = (boot_m[pick % len(boot_m), :1] + boot_m[pick % len(boot_m), 1:2] * lx[pos][None, :]
            + rng.normal(0, sig_m, (N_MC, npos))).astype(np.float32)
    mp_lo, mp_hi = np.zeros_like(est), np.zeros_like(est)
    mp_lo[pos], mp_hi[pos] = 10 ** np.percentile(sims, [2.5, 97.5], axis=0)
    del sims
    print(f'measured-only scenario: a={am:.3f} b={bm:.3f} (n={len(dm)}, {dm.country.nunique()} countries); '
          f'LOCO RMSE {sig_m:.3f}; bootstrap b 95% [{np.percentile(boot_m[:, 1], 2.5):.2f}, {np.percentile(boot_m[:, 1], 97.5):.2f}]')

    adm = outfall_admin()
    v1 = pd.read_csv(ROOT / 'data/processed/final_ranking_v2.csv', usecols=['lon', 'lat', 'final_ton_yr'])
    assert np.allclose(v1['lon'], P['lon']) and np.allclose(v1['lat'], P['lat'])
    hr = pd.read_csv(ROOT / 'data/processed/hydrorivers_at_outfalls.csv', usecols=['HYRIV_ID', 'UPLAND_SKM', 'DIS_AV_CMS'])

    def rank(v):
        return pd.Series(v).rank(ascending=False, method='min').astype(int).values

    r = pd.DataFrame({
        'lon': P['lon'].values, 'lat': P['lat'].values,
        'country_iso': P['country_iso'].values, 'admin1': adm['admin1'].values,
        'HYRIV_ID': hr['HYRIV_ID'].values, 'upland_km2': hr['UPLAND_SKM'].values,
        'discharge_cms': hr['DIS_AV_CMS'].values,
        'meijer_ton_yr': P['E_raw'].values, 'plastic_ratio': P['plastic_ratio'].values,
        'E_plastic_only': E,
        'v2_ton_yr': est, 'v2_ci_lo': lo, 'v2_ci_hi': hi, 'v2_pi_lo': pi_lo, 'v2_pi_hi': pi_hi,
        'v1_ton_yr': v1['final_ton_yr'].values,
        'v2m_ton_yr': est_m, 'v2m_ci_lo': m_lo, 'v2m_ci_hi': m_hi, 'v2m_pi_lo': mp_lo, 'v2m_pi_hi': mp_hi,
    }, index=P.index)
    r['rank_v2m'] = rank(r['v2m_ton_yr'])
    r['rank_v2'] = rank(r['v2_ton_yr'])
    r['rank_v2_lo'], r['rank_v2_hi'] = rank_lo, rank_hi
    r['rank_meijer'] = rank(r['meijer_ton_yr'])
    r['rank_v1'] = rank(r['v1_ton_yr'])
    with np.errstate(divide='ignore', invalid='ignore'):
        r['ratio_v2_meijer'] = r['v2_ton_yr'] / r['meijer_ton_yr']
        r['ratio_v2_v1'] = r['v2_ton_yr'] / r['v1_ton_yr']
    r.index.name = 'outfall_idx'
    OUT.mkdir(parents=True, exist_ok=True)
    r.to_csv(OUT / 'ranking_v2.csv')

    # ---- summaries
    def share_top(v, n):
        s = np.sort(v)[::-1]
        return s[:n].sum() / s.sum()

    def n80(v):
        s = np.sort(v)[::-1]
        return int(np.searchsorted(np.cumsum(s) / s.sum(), 0.8) + 1)

    smear = 10 ** (0.5 * (sigma * np.log(10)) ** 2 / np.log(10))  # E[10^eps], eps~N(0,sigma)
    res = np.log10(d['obs_annual'].values) - model.predict(d)
    duan = float(np.average(10 ** res, weights=d['w_ivar'].values))
    sens = SENSITIVITY_MODEL().fit(d)
    est_s = np.where(pos, 10 ** (sens.coef_[0] + sens.coef_[1] * lx), 0.0)
    summ = pd.DataFrame([
        dict(quantity='a', value=a), dict(quantity='b', value=b),
        dict(quantity='b_boot_lo', value=np.percentile(boot[:, 1], 2.5)),
        dict(quantity='b_boot_hi', value=np.percentile(boot[:, 1], 97.5)),
        dict(quantity='loco_rmse_dex', value=sigma),
        dict(quantity='total_meijer_t', value=r.meijer_ton_yr.sum()),
        dict(quantity='total_v1_t', value=r.v1_ton_yr.sum()),
        dict(quantity='total_v2_t', value=est.sum()),
        dict(quantity='total_v2_lo_t', value=np.percentile(totals_boot, 2.5)),
        dict(quantity='total_v2_hi_t', value=np.percentile(totals_boot, 97.5)),
        dict(quantity='total_v2_mean_unbiased_t', value=est.sum() * smear),
        dict(quantity='smearing_factor', value=smear),
        dict(quantity='duan_factor', value=duan),
        dict(quantity='total_v2_duan_t', value=est.sum() * duan),
        dict(quantity='sens_japan_one_a', value=sens.coef_[0]), dict(quantity='sens_japan_one_b', value=sens.coef_[1]),
        dict(quantity='sens_japan_one_total_t', value=est_s.sum()),
        dict(quantity='sens_japan_one_top1000_share', value=share_top(est_s, 1000)),
        dict(quantity='sens_japan_one_n80', value=n80(est_s)),
        dict(quantity='m_n_obs', value=len(dm)), dict(quantity='m_n_countries', value=dm.country.nunique()),
        dict(quantity='m_a', value=am), dict(quantity='m_b', value=bm),
        dict(quantity='m_b_boot_lo', value=np.percentile(boot_m[:, 1], 2.5)),
        dict(quantity='m_b_boot_hi', value=np.percentile(boot_m[:, 1], 97.5)),
        dict(quantity='m_p_b_lt_1', value=(boot_m[:, 1] < 1).mean()),
        dict(quantity='m_loco_rmse_dex', value=sig_m),
        dict(quantity='m_total_t', value=est_m.sum()),
        dict(quantity='m_total_lo_t', value=np.percentile(totals_boot_m, 2.5)),
        dict(quantity='m_total_hi_t', value=np.percentile(totals_boot_m, 97.5)),
        dict(quantity='m_top1000_share', value=share_top(est_m, 1000)),
        dict(quantity='m_n80', value=n80(est_m)),
        *[dict(quantity=f'top1000_share_{k}', value=share_top(r[c].values, 1000))
          for k, c in [('meijer', 'meijer_ton_yr'), ('v1', 'v1_ton_yr'), ('v2', 'v2_ton_yr')]],
        *[dict(quantity=f'n80_{k}', value=n80(r[c].values))
          for k, c in [('meijer', 'meijer_ton_yr'), ('v1', 'v1_ton_yr'), ('v2', 'v2_ton_yr')]],
    ])
    RES.mkdir(parents=True, exist_ok=True)
    summ.to_csv(RES / 'phase5_ranking_summary.csv', index=False)

    cty = r.groupby(r['country_iso'].fillna('(none)'))[['meijer_ton_yr', 'v1_ton_yr', 'v2_ton_yr']].sum()
    for c in cty.columns:
        cty[c.replace('_ton_yr', '_share')] = cty[c] / cty[c].sum()
    cty['rank_v2'] = cty['v2_ton_yr'].rank(ascending=False, method='min').astype(int)
    cty['rank_meijer'] = cty['meijer_ton_yr'].rank(ascending=False, method='min').astype(int)
    cty = cty.sort_values('v2_ton_yr', ascending=False)
    cty.to_csv(RES / 'phase5_ranking_countries.csv')
    top = r.sort_values('rank_v2').head(50)
    top.to_csv(RES / 'phase5_ranking_top50.csv')

    pd.set_option('display.width', 220)
    print(summ.round(3).to_string(index=False))
    print('\ncountries (top 15 by v2):')
    print(cty.head(15)[['meijer_ton_yr', 'v1_ton_yr', 'v2_ton_yr', 'v2_share', 'rank_meijer', 'rank_v2']]
          .round(3).to_string())
    print('\ntop 15 outfalls:')
    print(top.head(15)[['country_iso', 'admin1', 'meijer_ton_yr', 'v2_ton_yr', 'v2_ci_lo', 'v2_ci_hi',
                        'v2_pi_lo', 'v2_pi_hi', 'rank_v2_lo', 'rank_v2_hi', 'rank_meijer', 'rank_v1']]
          .round(0).to_string())


if __name__ == '__main__':
    main()
