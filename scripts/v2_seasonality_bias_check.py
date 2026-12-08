"""Red-team check: are partial-year S3 campaigns biased by the season they sampled?

For each observation, seasonal coverage factor
    s = (mean Meijer-modelled t/month over the sampled months * 12) / (Meijer annual t/yr at the
        matched outfalls, E_raw),
using Meijer's own monthly modelled series from Table S3 (single-month campaigns: that
month's modelled value). s < 1: sampled the model's drier months (annualised obs biased
low); s > 1: wetter. Full-year / annual rows: s = 1 by construction.
Corrected obs = obs_annual / s**k, k = 1 (model seasonality), 2, 3 (stress test: observed
seasonality is much stronger than modelled, e.g. Motagua obs range 2-251 vs model 9-36).

Output: results/v2/redteam_seasonality_{obs,fits}.csv
Run:  .river-env/bin/python scripts/v2_seasonality_bias_check.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.meijer_s3 import MULTI, SINGLE  # noqa: E402
from src.eval.cv import LogLog, cluster_bootstrap, evaluate  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'


def main():
    d = load_obs()
    # denominator: Meijer's full-year value at the matched outfalls (E_raw). NOT
    # model_annual_s3, which is itself mean(sampled months) * 12 (s would be 1 by construction).
    s = pd.Series(1.0, index=d.name.values)
    meijer_annual = d.set_index('name')['E_raw']
    for name, (_, obs, mod) in MULTI.items():
        if name in s.index and len(mod) < 12:
            s[name] = np.mean(mod) * 12 / meijer_annual[name]
    for name, _, obs, mod in SINGLE:
        if name in s.index:
            s[name] = mod * 12 / meijer_annual[name]
    d['season_factor'] = s.reindex(d.name).values
    part = d[d.n_months < 12]
    print(f'{len(d)} obs: {int((d.n_months >= 12).sum())} full-year, {len(part)} partial-year')
    print(part[['name', 'country', 'n_months', 'season_factor']].round(2).sort_values('season_factor').to_string(index=False))

    y0 = np.log10(d['obs_annual'])
    lx = np.log10(d['E_plastic_only'])
    res = y0 - LogLog('E_plastic_only').fit(d).predict(d)
    rho = stats.spearmanr(np.log10(part.season_factor), res[part.index])
    rho_e = stats.spearmanr(np.log10(part.season_factor), lx[part.index])
    print(f'\npartial-year obs: Spearman(log s, residual) = {rho.statistic:+.2f} (p={rho.pvalue:.2f}); '
          f'Spearman(log s, log E) = {rho_e.statistic:+.2f} (p={rho_e.pvalue:.2f})')

    rows = []
    for k in (0, 1, 2, 3):
        dk = d.copy()
        dk['obs_annual'] = d['obs_annual'] / d['season_factor'] ** k
        for dn, dd in [('all', dk), ('no_kuantan', dk[dk.name != 'Kuantan'].reset_index(drop=True))]:
            m = LogLog('E_plastic_only').fit(dd)
            cv = evaluate([LogLog('E_plastic_only')], dd, schemes=('loco',)).iloc[0]
            bt = cluster_bootstrap(LogLog('E_plastic_only'), dd, n_boot=1000)
            mot = dd.index[dd.name == 'Motagua'][0]
            rows.append(dict(k=k, dataset=dn, a=m.coef_[0], b=m.coef_[1],
                             b_lo=np.percentile(bt[:, 1], 2.5), b_hi=np.percentile(bt[:, 1], 97.5),
                             p_b_lt_1=(bt[:, 1] < 1).mean(), rmse_loco=cv['rmse'],
                             motagua_obs_t_yr=dd.loc[mot, 'obs_annual']))
    f = pd.DataFrame(rows)
    RES.mkdir(parents=True, exist_ok=True)
    d[['name', 'country', 'n_months', 's3_group', 'season_factor', 'obs_annual', 'E_plastic_only']].to_csv(
        RES / 'redteam_seasonality_obs.csv', index=False)
    f.to_csv(RES / 'redteam_seasonality_fits.csv', index=False)
    print('\nrefits with obs / s^k (k=0: as used):')
    print(f.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
