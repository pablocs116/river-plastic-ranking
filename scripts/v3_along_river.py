"""V3 along-river test: does plastic flux change downstream the way the models' river transport implies?

Meijer et al. (2021, Eq. 5) let plastic reach the ocean with P(O) = p_bar ** D_River, where D_River is the distance
to the ocean in km and p_bar the mean per-cell probability min(theta*SO + iota, 1) * min(kappa*Q + mu, 1). With
the best-calibrated values (theta 1e-4, iota 0.999, kappa 5e-8, mu 0.99; SI Table S15) p_bar ~ 0.99 per km for any
river below ~20,000 m3/s: an e-folding retention length of ~100 km. Lebreton et al. (2017) have no in-river
retention (inputs accumulate to the outlet).

Test: pairs of sites on the same flow path, measured by the same campaign with the same method and in the same
period. For a retention rate k (per km) the expected flux at site s is
    F(s) = sum over reaches r upstream of s of  S_r * exp(-k * (dist_r - dist_s))
with S_r a source proxy (VIIRS 2021 night light at the reach x reach catchment area; sensitivity: x the country's
mismanaged-waste rate per person from Gonzalez-Fernandez et al. 2021 Supplementary Data 4). The observed
downstream/upstream ratio is compared with F(down)/F(up) for k = 0 (no retention), k = -ln(0.99) (Meijer) and the
best-fitting k. Units cancel in the ratio, so item counts can be used.

Exclusions: the Rhine delta below Emmerich (HydroRIVERS routes the whole Rhine down one distributary) and the
Lake Constance pair (Hard -> Konstanz) are reported separately. Odaw (all four sites on one HydroRIVERS reach)
and the Red River split are descriptive checks only.

Outputs: data/reference/v3/alongriver_pairs.csv, alongriver_fit.csv, alongriver_sites.csv;
alongriver_curve.csv; figure results/figures/v3/fig8_along_river.png (v3_along_river_figure.py, working copy).
Run: .river-env/bin/python scripts/v3_along_river.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
VIIRS = ROOT / 'data/raw/viirs/VNL_v21_npp_2021_global_vcmslcfg_c202205302300.median_masked.dat.tif'
RIMMEL_X = ROOT / 'data/raw/v3/manual/rimmel2021/MOESM3_ESM.xlsx'
K_MEIJER = -np.log(0.99)
CAMPAIGNS = ['kuizenga2023_rhine', 'procop2024_danube_ro', 'pessenlehner2024_danube_at', 'vanemmerik2023_meuseflood', 'hurley2025_bago']
DELTA = {'kuizenga2023_nijmegen', 'kuizenga2023_gorinchem', 'kuizenga2023_rotterdam', 'kuizenga2023_spijkenisse'}
LAKE_PAIR = ('kuizenga2023_hard', 'kuizenga2023_konstanz')
K_GRID = np.concatenate([[0.0], np.geomspace(1e-4, 1.0, 500)])


def network():
    z = np.load(ROOT / 'data/processed/v2/cache/hydrorivers_reach_attrs.npz')
    d = {k: z[k] for k in z.files}
    order = np.argsort(d['NEXT_DOWN'], kind='stable')
    d['_order'], d['_nd_sorted'] = order, d['NEXT_DOWN'][order]
    d['_pos'] = pd.Series(np.arange(len(d['HYRIV_ID'])), index=d['HYRIV_ID'])
    return d


def upstream(net, hid):
    """indices of all reaches draining to reach hid (inclusive)"""
    out, stack = [], [int(net['_pos'][hid])]
    while stack:
        i = stack.pop()
        out.append(i)
        lo, hi = np.searchsorted(net['_nd_sorted'], [net['HYRIV_ID'][i], net['HYRIV_ID'][i] + 1])
        stack.extend(net['_order'][lo:hi].tolist())
    return np.array(out)


def viirs_at(x, y):
    with rasterio.open(VIIRS) as src:
        w = from_bounds(x.min() - .01, y.min() - .01, x.max() + .01, y.max() + .01, src.transform)
        w = w.round_offsets().round_lengths()
        a = src.read(1, window=w).astype('float32')
        t = src.window_transform(w)
        nod = src.nodata
    c = np.clip(((x - t.c) / t.a).astype(int), 0, a.shape[1] - 1)
    r = np.clip(((y - t.f) / t.e).astype(int), 0, a.shape[0] - 1)
    v = a[r, c]
    if nod is not None:
        v = np.where(v == nod, 0, v)
    return np.clip(np.nan_to_num(v), 0, None)


def mpw_rate(x, y):
    """mismanaged waste per person (kg/day) by country, RIMMEL Supplementary Data 4; NaN outside its list"""
    import geopandas as gpd
    w = pd.read_excel(RIMMEL_X, sheet_name='S. Data 4_MismanagedWasteRates')
    w = w.rename(columns={w.columns[0]: 'country', w.columns[8]: 'rate'})[['country', 'rate']]
    ne = gpd.read_file(next((ROOT / 'data/raw/ne_110m_admin_0_countries').glob('*.shp')))[['NAME', 'geometry']]
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(x, y), crs=ne.crs)
    j = gpd.sjoin(pts, ne, how='left', predicate='within')
    j = j[~j.index.duplicated()]
    alias = {'Bosnia and Herz.': 'Bosnia And Herzegovina', 'Czechia': 'Czech Republic', 'Macedonia': 'North Macedonia'}
    names = j.NAME.replace(alias)
    rate = names.map(w.set_index('country').rate)
    return rate.values


def site_table():
    q = pd.read_csv(REF / 'observations_qc.csv')
    s = q[q.campaign_id.isin(CAMPAIGNS) & q.site_HYRIV_ID.notna() & (q.variant_role != 'variant')].copy()
    s['obs'] = np.where(s.quantity == 'items', pd.to_numeric(s.value, errors='coerce'), s.plastic_t_yr)
    s['period'] = np.select([s.obs_id.str.endswith('_flood'), s.obs_id.str.endswith('_base')], ['flood', 'base'], 'all')
    s['unit'] = np.where(s.quantity == 'items', 'items/h', 't/yr')
    return s[['obs_id', 'campaign_id', 'river', 'site_name', 'site_lat', 'site_lon', 'site_HYRIV_ID', 'site_dist_to_mouth_km',
              'obs', 'unit', 'period', 'method_class']].reset_index(drop=True)


def main():
    net = network()
    s = site_table()
    # upstream sets and sources per site
    ups = {r.obs_id: upstream(net, int(r.site_HYRIV_ID)) for r in s.itertuples()}
    allidx = np.unique(np.concatenate(list(ups.values())))
    x, y = net['x'][allidx], net['y'][allidx]
    light = np.zeros(len(allidx))
    for c in s.campaign_id.unique():  # one raster window per basin
        k = np.unique(np.concatenate([ups[o] for o in s.obs_id[s.campaign_id == c]]))
        m = np.isin(allidx, k)
        light[m] = viirs_at(x[m], y[m])
    area = net['CATCH_SKM'][allidx]
    rate = mpw_rate(x, y)
    rate = np.where(np.isnan(rate), np.nanmedian(rate), rate)
    src = {'light': pd.Series(light * area, index=allidx), 'light x MPW rate': pd.Series(light * area * rate, index=allidx)}
    dist = pd.Series(net['DIST_DN_KM'][allidx].astype(float), index=allidx)

    # per site: sources binned by along-river distance to the site (1 km bins), so F(k) is a short weighted sum
    sidx = s.set_index('obs_id')
    hist = {}
    for o in s.obs_id:
        u = ups[o]
        d0 = net['DIST_DN_KM'][int(net['_pos'][int(sidx.at[o, 'site_HYRIV_ID'])])]
        b = np.floor((dist.loc[u].values - d0).clip(min=0)).astype(int)
        for proxy in src:
            hist[o, proxy] = np.bincount(b, weights=src[proxy].loc[u].values)
    edges = {o: np.arange(len(hist[o, 'light'])) + 0.5 for o in s.obs_id}

    def F(o, k, proxy):
        return float((hist[o, proxy] * np.exp(-k * edges[o])).sum())

    # consecutive pairs on the same flow path (nearest downstream site of the same campaign and period)
    pos = net['_pos']
    rows = []
    for (c, per), g in s.groupby(['campaign_id', 'period']):
        for a in g.itertuples():
            h, path = int(a.site_HYRIV_ID), []
            while h != 0:
                path.append(h)
                h = int(net['NEXT_DOWN'][pos[h]])
            cand = g[(g.obs_id != a.obs_id) & g.site_HYRIV_ID.astype(int).isin(path) & (g.site_HYRIV_ID != a.site_HYRIV_ID)]
            if cand.empty:
                continue
            b = cand.loc[cand.site_HYRIV_ID.astype(int).map(path.index).idxmin()]
            note = 'delta (excluded)' if (a.obs_id in DELTA or b.obs_id in DELTA) else ('Lake Constance' if (a.obs_id, b.obs_id) == LAKE_PAIR else 'main')
            rows.append(dict(campaign_id=c, period=per, up=a.obs_id, down=b.obs_id, river=a.river, unit=a.unit,
                             dist_up_km=a.site_dist_to_mouth_km, dist_down_km=b.site_dist_to_mouth_km, obs_up=a.obs, obs_down=b.obs, set=note))
    p = pd.DataFrame(rows)
    p['dkm'] = p.dist_up_km - p.dist_down_km
    p['log_obs_ratio'] = np.log10(p.obs_down / p.obs_up)
    for proxy in src:
        tag = 'light' if proxy == 'light' else 'lightmpw'
        for name, k in (('none', 0.0), ('meijer', K_MEIJER)):
            p[f'log_pred_{name}_{tag}'] = [np.log10(F(r.down, k, proxy) / F(r.up, k, proxy)) for r in p.itertuples()]

    # fit k on the main pairs, and on subsets
    fits, curves = [], []
    main_all = p[p.set == 'main']
    subsets = {'all main pairs': main_all,
               'without the Meuse flood pairs': main_all[main_all.period != 'flood'],
               'Rhine profile only (snapshot)': main_all[main_all.campaign_id == 'kuizenga2023_rhine'],
               'without the Rhine profile': main_all[main_all.campaign_id != 'kuizenga2023_rhine']}
    for proxy in src:
        tag = 'light' if proxy == 'light' else 'lightmpw'
        for label, main in subsets.items():
            P = np.vstack([[np.log10(F(r.down, k, proxy) / F(r.up, k, proxy)) for k in K_GRID] for r in main.itertuples()])
            obs = main.log_obs_ratio.values[:, None]
            sse = ((obs - P) ** 2).sum(0)
            kb = K_GRID[sse.argmin()]
            curves.append(pd.DataFrame(dict(proxy=proxy, subset=label, k_per_km=K_GRID, rms_dex=np.sqrt(sse / len(main)))))
            rng = np.random.default_rng(20261209)
            boot = np.array([K_GRID[(((obs[i] - P[i]) ** 2).sum(0)).argmin()]
                             for i in (rng.integers(0, len(main), len(main)) for _ in range(2000))])
            rms = lambda k: np.sqrt(sse[np.argmin(abs(K_GRID - k))] / len(main))
            ef = lambda k: 1 / k if k > 0 else np.inf
            fits.append(dict(proxy=proxy, subset=label, n_pairs=len(main), k_best_per_km=kb, efold_km_best=ef(kb),
                             efold_km_ci_lo=ef(np.percentile(boot, 97.5)), efold_km_ci_hi=ef(np.percentile(boot, 2.5)),
                             share_boot_k0=float((boot == 0).mean()), share_boot_k_ge_meijer=float((boot >= K_MEIJER).mean()),
                             rms_dex_none=rms(0.0), rms_dex_meijer=rms(K_MEIJER), rms_dex_best=rms(kb),
                             mean_resid_none=float((obs[:, 0] - P[:, 0]).mean()),
                             mean_resid_meijer=float((obs[:, 0] - P[:, np.argmin(abs(K_GRID - K_MEIJER))]).mean())))
            if label == 'all main pairs':
                p[f'log_pred_best_{tag}'] = [np.log10(F(r.down, kb, proxy) / F(r.up, kb, proxy)) for r in p.itertuples()]
    f = pd.DataFrame(fits)
    # site table with predicted relative flux (for profiles)
    for name, k in (('none', 0.0), ('meijer', K_MEIJER), ('best', f.loc[(f.proxy == 'light') & (f.subset == 'all main pairs'), 'k_best_per_km'].iloc[0])):
        s[f'F_{name}'] = [F(o, k, 'light') for o in s.obs_id]
    p.to_csv(REF / 'alongriver_pairs.csv', index=False, float_format='%.5g')
    f.to_csv(REF / 'alongriver_fit.csv', index=False, float_format='%.5g')
    pd.concat(curves).to_csv(REF / 'alongriver_curve.csv', index=False, float_format='%.5g')
    s.to_csv(REF / 'alongriver_sites.csv', index=False, float_format='%.6g')
    with pd.option_context('display.width', 250, 'display.max_rows', 100):
        print(p[['campaign_id', 'period', 'up', 'down', 'set', 'dkm', 'log_obs_ratio', 'log_pred_none_light', 'log_pred_meijer_light', 'log_pred_best_light']].round(2).to_string(index=False))
        print(f.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
