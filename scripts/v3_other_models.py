"""V3 L4 side analysis: does the Meijer pattern (slopes < 1 inside comparable data, method offsets) repeat
for another global model? Model tested: Lebreton et al. (2017), Nat. Commun. 8:15611
(figshare 10.6084/m9.figshare.4725541: 40,760 river-mouth points, plastic input t/yr low/mid/high, catchment area).

Matching (same units and same outlets as the Meijer test):
1. each Lebreton mouth point -> a HydroRIVERS outlet reach (NEXT_DOWN == 0) within MATCH_KM, choosing the reach that
   minimises |log10(Lebreton area / UPLAND_SKM)| + distance / MATCH_KM (area agreement avoids snapping a large
   river's mouth onto an adjacent coastal creek);
2. Lebreton per analysis unit = sum over the outlet reaches of the unit's Meijer outfalls (ranking_v2 HYRIV_ID),
   i.e. the same outlet set that gives the unit's Meijer value.
Analyses (Tobit, unit bootstrap; functions of v3_revalidate2 / v3_redteam), each for Meijer and Lebreton on the
same units: pooled fit; within-group slopes vs the attenuation expected from 0.4 / 0.6 dex noise; method x region
offsets at slope 1; model-model agreement.
Input  data/raw/lebreton2017/shp/PlasticRiverInputs.shp (not redistributed)
Output data/reference/v3/othermodels_units.csv, othermodels_summary.csv
Run with the venv: .river-env/bin/python scripts/v3_other_models.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from v3_revalidate import REF, units, vis_out  # noqa: E402
from v3_revalidate2 import tobit  # noqa: E402
from v3_redteam import unit_covariates  # noqa: E402

MATCH_KM = 20.0
N_BOOT = 300
rng = np.random.default_rng(7)


def xyz(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat)
    return np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def lebreton_by_outlet():
    import geopandas as gpd
    g = gpd.read_file(ROOT / 'data/raw/lebreton2017/shp/PlasticRiverInputs.shp')
    g = g[g.i_mid > 0]
    lon, lat, area = g.geometry.x.values, g.geometry.y.values, g['area'].values / 1e6  # column 'area' (m2) -> km2, not GeoSeries.area
    z = np.load(ROOT / 'data/processed/v2/cache/hydrorivers_reach_attrs.npz')
    o = z['NEXT_DOWN'] == 0
    hid, up, x, y = z['HYRIV_ID'][o], z['UPLAND_SKM'][o], z['x'][o].astype(float), z['y'][o].astype(float)
    tree = cKDTree(xyz(x, y))
    r = 2 * np.sin(MATCH_KM / 6371.0 / 2)
    rows = []
    for k, cand in enumerate(tree.query_ball_point(xyz(lon, lat), r)):
        if not cand:
            continue
        cand = np.array(cand)
        d = 6371.0 * 2 * np.arcsin(np.linalg.norm(xyz(lon[k:k + 1], lat[k:k + 1]) - xyz(x[cand], y[cand]), axis=1) / 2)
        score = np.abs(np.log10(max(area[k], 1e-3) / np.maximum(up[cand], 1e-3))) + d / MATCH_KM
        j = cand[np.argmin(score)]
        rows.append((hid[j], g.i_low.values[k], g.i_mid.values[k], g.i_high.values[k], area[k], up[j]))
    m = pd.DataFrame(rows, columns=['HYRIV_ID', 'i_low', 'i_mid', 'i_high', 'leb_area_km2', 'upland_km2'])
    print(f'Lebreton points with input > 0: {len(g)}, matched to an outlet within {MATCH_KM:.0f} km: {len(m)} '
          f'({m.i_mid.sum() / g.i_mid.sum():.1%} of global input)')
    return m.groupby('HYRIV_ID').agg(leb_low=('i_low', 'sum'), leb_mid=('i_mid', 'sum'), leb_high=('i_high', 'sum'),
                                     leb_area_km2=('leb_area_km2', 'max'), upland_km2=('upland_km2', 'first'), n_leb=('i_mid', 'size'))


def unit_table(rule=None):
    """rule: visibility rule passed to units() (None = env V3_VISIBILITY, '' = uncorrected)"""
    q = pd.read_csv(REF / 'observations_qc.csv')
    d = unit_covariates(q, units(q, rule))
    rk = pd.read_csv(ROOT / 'data/processed/v2/ranking_v2.csv', index_col='outfall_idx')
    lb = lebreton_by_outlet()
    t = q[q.model_test == 'y'].groupby('analysis_unit').outfall_idx.first()
    rec = []
    for u, idx in t.items():
        reaches = set(rk.loc[[int(i) for i in str(idx).split(';')], 'HYRIV_ID'])
        k = lb.index.intersection(list(reaches))
        rec.append(dict(analysis_unit=u, n_reaches=len(reaches), n_reaches_lebreton=len(k),
                        lebreton_t_yr=lb.loc[k, 'leb_mid'].sum(), lebreton_lo=lb.loc[k, 'leb_low'].sum(),
                        lebreton_hi=lb.loc[k, 'leb_high'].sum(),
                        area_ratio=(lb.loc[k, 'leb_area_km2'].max() / lb.loc[k, 'upland_km2'].max()) if len(k) else np.nan))
    d = d.merge(pd.DataFrame(rec), on='analysis_unit', how='left')
    return d


def fit(d, col):
    X = np.column_stack([np.ones(len(d)), np.log10(d[col].values)])
    y, s, c = np.log10(d.obs_t_yr.values), d.sigma_dex.values, d.censored.values
    p, _ = tobit(X, y, s, c)
    bs = [tobit(X[i], y[i], s[i], c[i], start=p)[0][1] for i in (rng.integers(0, len(d), len(d)) for _ in range(N_BOOT))
          if np.unique(X[i][:, 1]).size > 3 and (~c[i]).sum() >= 4]
    vx = X[:, 1].var(ddof=1)
    return dict(n_units=len(d), n_censored=int(c.sum()), sd_logE=np.sqrt(vx), slope=p[1], ci_lo=np.percentile(bs, 2.5),
                ci_hi=np.percentile(bs, 97.5), intercept=p[0], scatter_dex=np.exp(p[-1]),
                expected_su04=1 - 0.16 / vx, expected_su06=1 - 0.36 / vx,
                implied_sigma_u=np.sqrt(max(1 - p[1], 0) * vx))


def offsets(d, col):
    surf = d.method_class.isin(['surface_visual', 'camera']).astype(float).values
    X = np.column_stack([np.ones(len(d)), surf, d.europe.astype(float).values])
    y = np.log10(d.obs_t_yr.values) - np.log10(d[col].values)
    s, c = d.sigma_dex.values, d.censored.values
    p, _ = tobit(X, y, s, c)
    B = np.array([tobit(X[i], y[i], s[i], c[i], start=p)[0][:3] for i in (rng.integers(0, len(d), len(d)) for _ in range(N_BOOT))
                  if np.linalg.matrix_rank(X[i]) == 3 and (~c[i]).sum() >= 4])
    names = ['capture methods outside Europe (level)', 'surface counting (added)', 'Europe (added)']
    return [dict(term=n, estimate=p[j], ci_lo=np.percentile(B[:, j], 2.5), ci_hi=np.percentile(B[:, j], 97.5))
            for j, n in enumerate(names)]


def main():
    d = unit_table()
    d.to_csv(vis_out(REF / 'othermodels_units.csv'), index=False, float_format='%.5g')
    miss = d[~(d.lebreton_t_yr > 0)]
    print(f'units: {len(d)}; without a Lebreton value: {len(miss)} {miss.river.tolist()}')
    d = d[d.lebreton_t_yr > 0].reset_index(drop=True)
    a = d.area_ratio
    print(f'Lebreton catchment area / HydroRIVERS outlet upland: median {a.median():.2f}, '
          f'within x2: {((a > .5) & (a < 2)).mean():.0%}, within x5: {((a > .2) & (a < 5)).mean():.0%}')
    lm, ll = np.log10(d.meijer_t_yr), np.log10(d.lebreton_t_yr)
    print(f'model-model agreement on these units: r = {np.corrcoef(lm, ll)[0, 1]:.2f}, '
          f'SD of log10(Lebreton/Meijer) = {(ll - lm).std():.2f} dex, median ratio {10 ** np.median(ll - lm):.2f}')
    groups = {'all units': d, 'Europe': d[d.europe], 'outside Europe': d[~d.europe],
              'surface counting': d[d.method_class.isin(['surface_visual', 'camera'])]}
    rows = []
    for model, col in (('Meijer 2021', 'meijer_t_yr'), ('Lebreton 2017', 'lebreton_t_yr')):
        for gname, g in groups.items():
            rows.append(dict(model=model, analysis='slope', group=gname, **fit(g.reset_index(drop=True), col)))
        for r in offsets(d, col):
            rows.append(dict(model=model, analysis='offset at slope 1', group=r.pop('term'), **r))
    out = pd.DataFrame(rows)
    out.to_csv(vis_out(REF / 'othermodels_summary.csv'), index=False, float_format='%.4g')
    with pd.option_context('display.width', 250, 'display.max_columns', 20):
        print(out.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
