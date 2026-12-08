"""Red-team 7: could a size-dependent measurement undercount explain the slope < 1?

Bias model: log10 obs_measured = log10 obs_true - gamma * (log10 E - mean log10 E): the undercount
grows by gamma dex per tenfold increase of E. Then b_measured = b_true - gamma, so the tipping
point that makes b_true = 1 is gamma* = 1 - b (bootstrap over countries for its CI).
Translated into the relative undercount of the largest vs smallest observed river (x10^(gamma* * range))
and of the top-20 Meijer outfalls vs the median observation.

Detectability: if surface counting misses more plastic in large, high-discharge rivers, residuals
of the primary fit should decrease with log discharge at fixed E. Partial check on observations with
a single matched outfall (discharge = HydroRIVERS DIS_AV_CMS of that reach); Japan prefectures and
multi-outfall units excluded.
Output: results/v2/redteam_size_bias.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import cluster_bootstrap  # noqa: E402
from src.v2.primary import PRIMARY_MODEL, primary_obs  # noqa: E402

RES = ROOT / 'results/v2'


def main():
    d = primary_obs()
    m = PRIMARY_MODEL().fit(d)
    b = m.coef_[1]
    bt = cluster_bootstrap(PRIMARY_MODEL(), d, n_boot=2000)[:, 1]
    g = 1 - b
    g_lo, g_hi = np.percentile(1 - bt, [2.5, 97.5])
    lx = np.log10(d.E_plastic_only)
    rng_dec = lx.max() - lx.min()
    iqr_dec = lx.quantile(.75) - lx.quantile(.25)
    r = pd.read_csv(ROOT / 'data/processed/v2/ranking_v2.csv')
    top20 = np.log10(r.nsmallest(20, 'rank_meijer').E_plastic_only).median()
    dec_top = top20 - lx.median()
    rows = [dict(quantity='b_primary', value=b),
            dict(quantity='gamma_star_dex_per_decade', value=g, lo=g_lo, hi=g_hi),
            dict(quantity='P(gamma_star>0) = P(b<1)', value=(bt < 1).mean()),
            dict(quantity='observed range (decades of E)', value=rng_dec),
            dict(quantity='undercount largest vs smallest obs (x)', value=10 ** (g * rng_dec),
                 lo=10 ** (max(g_lo, 0) * rng_dec), hi=10 ** (g_hi * rng_dec)),
            dict(quantity='undercount across interquartile range (x)', value=10 ** (g * iqr_dec)),
            dict(quantity='undercount Meijer top-20 vs median obs (x)', value=10 ** (g * dec_top),
                 lo=10 ** (max(g_lo, 0) * dec_top), hi=10 ** (g_hi * dec_top))]

    # detectability: residual vs log discharge at fixed E
    q = d[(d.n_outfalls == 1) & d.discharge_cms.gt(0)].copy()
    q['resid'] = np.log10(q.obs_annual) - m.predict(q)
    q['lq'] = np.log10(q.discharge_cms)
    # partial: regress out log E from both
    def part(y, x, z):
        ry = y - np.polyval(np.polyfit(z, y, 1), z)
        rx = x - np.polyval(np.polyfit(z, x, 1), z)
        return stats.spearmanr(rx, ry)
    pr = part(q.resid.values, q.lq.values, np.log10(q.E_plastic_only.values))
    sl = np.polyfit(q.lq, q.resid, 1)[0]
    rows += [dict(quantity='n obs with single outfall + discharge', value=len(q)),
             dict(quantity='n countries in that subset', value=q.country.nunique()),
             dict(quantity='partial Spearman(resid, log Q | log E)', value=pr.statistic, lo=pr.pvalue),
             dict(quantity='resid slope per decade of discharge (dex)', value=sl),
             dict(quantity='corr(log Q, log E) in subset', value=np.corrcoef(q.lq, np.log10(q.E_plastic_only))[0, 1])]
    f = pd.DataFrame(rows)
    RES.mkdir(parents=True, exist_ok=True)
    f.to_csv(RES / 'redteam_size_bias.csv', index=False)
    pd.set_option('display.width', 200)
    print(f.round(3).to_string(index=False))
    print('\n(lo column holds the p-value for the partial Spearman row)')
    print(q[['name', 'country', 'discharge_cms', 'E_plastic_only', 'resid']].round(2).sort_values('discharge_cms').to_string(index=False))


if __name__ == '__main__':
    main()
