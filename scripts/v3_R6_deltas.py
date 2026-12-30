"""Addendum R6 (docs/v3_conversion/R6_new_rivers_deltas_addendum.md): delta basins against the sum of all Meijer outfalls of
the delta, added to the U3 unit table, with every sensitivity fixed there before the fit.

Inputs : data/reference/v3/combined_U3_units_v2_C3.csv (Part 1 already in), observations_qc.csv, item_rows_harmonised.csv,
         river_outfalls.csv (coordinates), data/processed/recalibrated_emissions_v1.csv (meijer_ton_yr, same row order)
Outputs: data/reference/v3/R6_delta_units.csv, results/v3_R6_deltas.csv and .md
Run:  .river-env/bin/python scripts/v3_R6_deltas.py        (fits run in parallel, about a minute)
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from v3_ocean import ocean  # noqa: E402
from v3_U3_tobit import fit  # noqa: E402

REF = ROOT / 'data/reference/v3'
R_VIS = 1.33
SIGMA_MEKONG = 0.64  # V2 fallback
BOX = {'Mekong delta': (106.00, 106.95, 9.40, 10.40), 'Red River - Thai Binh delta': (105.98, 107.05, 19.85, 20.95),
       'Po delta': (12.25, 12.60, 44.75, 45.13)}  # lon0, lon1, lat0, lat1
N_BOX = {'Mekong delta': 38, 'Red River - Thai Binh delta': 24, 'Po delta': 3}  # counted before looking at model values
STRIP = 852 / (18 * 15)  # Nhat Tan: 18 points of 15 m on 852 m
BRIDGE8 = 762.0 / 490.1  # Odaw bridge 8 without negative-flow days / bridge 7 (items/h)
OLD_ODAW_LO = 'pinto2024_odaw|21576'


def delta_units():
    rec = pd.read_csv(ROOT / 'data/processed/recalibrated_emissions_v1.csv')
    xy = pd.read_csv(ROOT / 'river_outfalls.csv')
    assert len(rec) == len(xy)
    q = pd.read_csv(REF / 'observations_qc.csv').set_index('obs_id')
    it = pd.read_csv(REF / 'item_rows_harmonised.csv').set_index('obs_id')
    t = q.plastic_t_yr
    wet = t['mekong2023_down_wet'] + t['mekong2023_bassac_wet']
    dry = (t['mekong2023_down_dry'] + t['mekong2023_bassac_dry']) * R_VIS
    obs = {'Mekong delta': ((wet + dry) / 2, SIGMA_MEKONG, 'mekong2023 down + bassac, mean of wet and dry'),
           'Red River - Thai Binh delta': (t['vanthi2024_nhattan'] * R_VIS, q.sigma_obs_dex['vanthi2024_nhattan'], 'vanthi2024_nhattan x 1.33'),
           'Po delta': (it.plastic_t_yr['ispra2024_po'], it.sigma_total_dex['ispra2024_po'], 'ispra2024_po, one branch')}
    rows = []
    for k, (x0, x1, y0, y1) in BOX.items():
        i = xy.index[xy.lon.between(x0, x1) & xy.lat.between(y0, y1)]
        assert len(i) == N_BOX[k], (k, len(i))
        m = rec.meijer_ton_yr[i]
        rows.append(dict(analysis_unit='delta|' + k, cls='delta', river=k, obs_t_yr=obs[k][0], meijer_sum_t_yr=m.sum(),
                         n_outfalls=len(i), largest_outfall_share=m.max() / m.sum(), sig=obs[k][1], lb=True, n=1,
                         outfall=str(m.idxmax()), outfalls=';'.join(map(str, i)), source=obs[k][2]))
    d = pd.DataFrame(rows)
    d['lo'], d['lm'] = np.log10(d.obs_t_yr), np.log10(d.meijer_sum_t_yr)
    d['lr'] = d.lo - d.lm
    return d


def shift(u, unit, factor):
    v = u.copy()
    k = v.analysis_unit == unit
    assert k.sum() == 1, unit
    v.loc[k, 'lo'] += np.log10(factor)
    return v


def uncensor(u, k):
    v = u.copy()
    v.loc[k(v), 'lb'] = False
    return v


def job(a):
    name, u, seed = a
    return dict(fit=name, **fit(u.reset_index(drop=True), seed))


def main():
    u = pd.read_csv(REF / 'combined_U3_units_v2_C3.csv', dtype={'outfall': str})
    u['lb'] = u.lb.astype(str).eq('True')
    d = delta_units()
    d.to_csv(REF / 'R6_delta_units.csv', index=False, float_format='%.5g')
    full = pd.concat([u, d[[c for c in u.columns if c in d]]], ignore_index=True)
    xy = pd.read_csv(ROOT / 'river_outfalls.csv')
    full['ocean'] = [ocean(xy.lon[int(o)], xy.lat[int(o)]) for o in full.outfall]
    part1 = full[full.cls != 'delta']
    new = part1.analysis_unit.isin(['tiber2025|23713', 'aarhus2025|25210'])
    assert new.sum() == 2
    # fit (b), the set before R6: without the two new units and with the old Odaw value (890 items/h, 3 days, C3)
    b = part1[~new].copy()
    k = b.analysis_unit == OLD_ODAW_LO
    b.loc[k, 'lo'], b.loc[k, 'sig'] = np.log10(407.43), 0.84409
    aar, dl = (lambda v: v.analysis_unit == 'aarhus2025|25210'), (lambda v: v.cls == 'delta')
    pac = full.ocean == 'Pacific'
    S = [('(a) 66 units', part1[part1.cls != 'items_C'], 0), ('(b) 96 units, before R6', b, 1),
         ('(c) + Tiber, Aarhus, Odaw full year', part1, 1), ('(d) + the three deltas', full, 1),
         ('(d) Tiber x 2', shift(full, 'tiber2025|23713', 2), 1), ('(d) Aarhus not censored', uncensor(full, aar), 1),
         ('(d) Odaw bridge 8, no negative-flow days', shift(full, OLD_ODAW_LO, BRIDGE8), 1),
         ('(d) deltas not censored', uncensor(full, dl), 1),
         ('(d) Red River strips of 15 m', shift(full, 'delta|Red River - Thai Binh delta', STRIP), 1),
         ('(d) Red River strips of 15 m, deltas not censored', uncensor(shift(full, 'delta|Red River - Thai Binh delta', STRIP), dl), 1),
         ('Pacific, before R6', b[b.analysis_unit.isin(full.analysis_unit[pac])], 101), ('Pacific, (d)', full[pac], 101),
         ('Pacific, (d) deltas not censored', uncensor(full[pac], dl), 101)]
    with ProcessPoolExecutor(min(len(S), os.cpu_count() or 1)) as ex:
        t = pd.DataFrame(ex.map(job, S))
    ref = t.slope[0]
    t['shift_vs_66'] = np.where(t.fit.str.startswith('Pacific'), np.nan, t.slope - ref)
    t.to_csv(ROOT / 'results/v3_R6_deltas.csv', index=False, float_format='%.4g')
    L = ['# R6: Tiber, Aarhus, Odaw full year and delta basins', '',
         'Generated by `scripts/v3_R6_deltas.py`. Rules: `docs/v3_conversion/R6_new_rivers_deltas_addendum.md` (committed before the fit).',
         'Tobit, lower bounds censored, 95 % CI from 500 unit-bootstrap draws. The 66-unit fit is the primary result.', '',
         '| fit | n (censored) | slope [95 % CI] | shift vs 66 | intercept | scatter (dex) |', '|---|---|---|---|---|---|']
    for r in t.itertuples():
        s = '' if np.isnan(r.shift_vs_66) else f'{r.shift_vs_66:+.3f}'
        L.append(f'| {r.fit} | {r.n_units} ({r.n_censored}) | {r.slope:.3f} [{r.slope_lo:.3f}, {r.slope_hi:.3f}] | {s} | {r.intercept:.3f} | {r.scatter_dex:.3f} |')
    L += ['', '## Delta units', '', '| delta | outfalls | Meijer sum (t/yr) | share of the largest outfall | observed, lower bound (t/yr) | obs / model | sigma (dex) |', '|---|---|---|---|---|---|---|']
    for r in d.itertuples():
        L.append(f'| {r.river} | {r.n_outfalls} | {r.meijer_sum_t_yr:,.1f} | {r.largest_outfall_share:.0%} | {r.obs_t_yr:,.1f} | {10 ** r.lr:.3f} | {r.sig:.2f} |')
    (ROOT / 'results/v3_R6_deltas.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print('\n'.join(L))
    inbox = set(';'.join(d.outfalls).split(';'))
    print('\nunits already in the table inside a delta box:', part1[part1.outfall.isin(inbox)].analysis_unit.tolist())


if __name__ == '__main__':
    main()
