"""Red-team 1, follow-up checks on the seasonal correction (see v2_seasonality_bias_check.py).

2. Independent factor from ERA5-Land: s_era5 = mean basin runoff in the sampled calendar
   months / mean over all 12 months (2015-2025 monthly climatology, area-weighted over the
   outfall's HydroRIVERS basin, MAIN_RIV). Assumes plastic flux scales ~linearly with runoff.
   Campaign years (mostly pre-2015) are not covered, so this is climatological.
3. Free coefficient: log10 obs = a + b log10 E + c log10 s, c estimated (k = 1 fixed <=> c = -1).
4. Bracket: drop the 13 partial-year observations.

Sampled months from Meijer 2021 supplement Table S3 (p. 16-17).
Output: results/v2/redteam_seasonality2_{factors,fits}.csv
"""
import calendar
import sys
from pathlib import Path

import netCDF4 as nc
import numpy as np
import pandas as pd
from scipy import ndimage, stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import LogLog, cluster_bootstrap, evaluate  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

NC = ROOT / 'data/raw/era5/era5_land_monthly_runoff_2015_2025.nc'
CACHE = ROOT / 'data/processed/v2/cache'
RES = ROOT / 'results/v2'
M = {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}
SAMPLED = {  # Table S3 'Period'
    'Motagua': ['jan', 'may', 'jun', 'jul', 'aug', 'sep', 'oct'], 'Seine': ['mar', 'sep'],
    'Rhine': ['apr', 'nov'], 'Cengkareng': ['may', 'dec'],
    'Saigon': ['mar', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'],
    'Besos': ['nov', 'dec', 'jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug'],
    'Pasig': ['mar'], 'Tullahan': ['mar'], 'Meycuayan': ['mar'], 'Kuantan': ['nov'],
    'Ciliwung': ['may'], 'Pahang': ['nov'], 'Chao Phraya Nov': ['nov'],
}


def monthly_clim():
    f = CACHE / 'era5_monthly_clim_mm.npy'
    if f.exists():
        return np.load(f, mmap_mode='r')
    d = nc.Dataset(NC)
    t = nc.num2date(d['valid_time'][:], d['valid_time'].units)
    g = np.zeros((12, 1801, 3600), np.float32)
    n = np.zeros(12)
    for i, ti in enumerate(t):
        if 2015 <= ti.year <= 2025:
            days = calendar.monthrange(ti.year, ti.month)[1]
            g[ti.month - 1] += np.ma.filled(d['ro'][i].astype(np.float32), np.nan) * days * 1000
            n[ti.month - 1] += 1
    g /= n[:, None, None]
    land = np.isfinite(g[0])
    _, (ri, ci) = ndimage.distance_transform_edt(~land, return_indices=True)
    g = g[:, ri, ci]
    np.save(f, g)
    return g


def basin_monthly(g, outfall_idx):
    rk = np.load(CACHE / 'hydrorivers_reach_attrs.npz')
    main_riv = np.load(CACHE / 'hydrorivers_main_riv.npy')
    hr = pd.read_csv(ROOT / 'data/processed/hydrorivers_at_outfalls.csv', usecols=['HYRIV_ID'])
    pos = pd.Series(np.arange(len(rk['HYRIV_ID'])), index=rk['HYRIV_ID'])
    out = {}
    for name, oi in outfall_idx.items():
        mr = main_riv[pos[int(hr.HYRIV_ID[int(oi)])]]
        sel = np.flatnonzero(main_riv == mr)
        r = np.clip(np.rint((90 - rk['y'][sel]) / 0.1).astype(int), 0, 1800)
        c = np.rint(np.mod(rk['x'][sel], 360) / 0.1).astype(int) % 3600
        w = rk['CATCH_SKM'][sel]
        out[name] = (np.asarray(g[:, r, c]) * w).sum(1) / w.sum()  # 12 values, mm/month
    return out


def fit_row(label, dd, extra=()):
    m = LogLog('E_plastic_only', extra=list(extra)).fit(dd)
    bt = cluster_bootstrap(LogLog('E_plastic_only', extra=list(extra)), dd, n_boot=1000)
    cv = evaluate([LogLog('E_plastic_only', extra=list(extra))], dd, schemes=('loco',)).iloc[0]
    row = dict(variant=label, n=len(dd), b=m.coef_[1], b_lo=np.percentile(bt[:, 1], 2.5),
               b_hi=np.percentile(bt[:, 1], 97.5), p_b_lt_1=(bt[:, 1] < 1).mean(), rmse_loco=cv['rmse'])
    if extra:  # bootstrap of the extra coefficient needs full refits
        rng = np.random.default_rng(1)
        groups = {c: ix.values for c, ix in dd.groupby('country').groups.items()}
        keys, cs = list(groups), []
        for _ in range(1000):
            ix = np.concatenate([groups[keys[k]] for k in rng.choice(len(keys), len(keys))])
            if dd.iloc[ix]['country'].nunique() >= 3:
                cs.append(LogLog('E_plastic_only', extra=list(extra)).fit(dd.iloc[ix]).coef_[2])
        row.update(c=m.coef_[2], c_lo=np.percentile(cs, 2.5), c_hi=np.percentile(cs, 97.5))
    return row


def main():
    d = load_obs()
    s1 = pd.read_csv(RES / 'redteam_seasonality_obs.csv').set_index('name')['season_factor']
    d['s_meijer'] = d['name'].map(s1)
    g = monthly_clim()
    part = d[d['name'].isin(SAMPLED)]
    bm = basin_monthly(g, part.set_index('name')['outfall_idx'])
    s2 = {n: np.mean([v[M[m] - 1] for m in SAMPLED[n]]) / v.mean() for n, v in bm.items()}
    d['s_era5'] = d['name'].map(s2).fillna(1.0)
    fac = d.loc[d['name'].isin(SAMPLED), ['name', 'country', 'n_months', 's_meijer', 's_era5']]
    fac['months'] = fac['name'].map(lambda n: ','.join(SAMPLED[n]))
    rho = stats.spearmanr(np.log10(fac.s_meijer), np.log10(fac.s_era5))
    print(fac.round(2).sort_values('s_meijer').to_string(index=False))
    print(f'\nSpearman(log s_meijer, log s_era5) = {rho.statistic:+.2f} (p={rho.pvalue:.3f})')

    rows = [fit_row('as used (no correction)', d)]
    for col in ('s_meijer', 's_era5'):
        dk = d.copy()
        dk['obs_annual'] = d['obs_annual'] / d[col]
        rows.append(fit_row(f'k=1 {col}', dk))
        dk = d.copy()
        dk['log_s'] = np.log10(d[col])
        rows.append(fit_row(f'free coef on log {col}', dk, extra=('log_s',)))
    rows.append(fit_row('drop 13 partial-year', d[d.n_months >= 12].reset_index(drop=True)))
    f = pd.DataFrame(rows)
    fac.to_csv(RES / 'redteam_seasonality2_factors.csv', index=False)
    f.to_csv(RES / 'redteam_seasonality2_fits.csv', index=False)
    pd.set_option('display.width', 200)
    print('\n' + f.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
