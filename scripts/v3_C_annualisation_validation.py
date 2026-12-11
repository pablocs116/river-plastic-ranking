"""V3 Workstream C: validate the annualisation of short campaigns on long observational series.

Pre-registration: docs/v3_conversion/C_preregistration.md (frozen 2026-12-11, SHA-256 3a852c00...05a3ac65).
Ground truth = long continuous records only (no model values are read anywhere in this script).

Series (section 3): Three Rivers cameras (daily), KRAKE Rhine trap (14-day samples), Baltimore Trash Wheels
(dumpster weights spread over the days since the previous dumpster), Clean Currents (monthly).
Designs (section 4): D1, D3, D7, D14, D30, M2, M3. Families (section 5): C0 naive, C1 ERA5 k=1, C2 ERA5 k free (LOGO),
C3 = best of C1/C2 + design bias (LOGO).

Outputs (data/reference/v3/):
  annualisation_campaigns.csv  one row per simulated campaign: group, series, design, log10 error per family (held-out)
  annualisation_scores.csv     per family x design: group-median MdAE, bias, within 2x/3x, q5/q95
  annualisation_rule.csv       chosen family, k, bias per design, q5/q95 per design (input of v3_C_apply.py)
Run:  .river-env/bin/python scripts/v3_C_annualisation_validation.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
from v2_seasonality_checks2 import basin_monthly, monthly_clim  # noqa: E402

RAW = ROOT / 'data/raw/v3/manual'
REF = ROOT / 'data/reference/v3'
RNG = np.random.default_rng(42)
N_MULTI = 2000
KGRID = np.round(np.arange(0, 2.0001, 0.05), 2)
PRIMARY_DESIGNS = ['D1', 'D3', 'D7', 'M2']
# basin of each series: obs_id of the DB observation that carries the outfall (only these columns are read)
BASIN_OBS = {'TR-OZ': 'mani2026_ozama', 'TR-UM25': 'mani2026_umgeni', 'TR-UM025': 'mani2026_umgeni',
             'TR-CP': 'mani2026_chaophraya', 'KR': 'gnann2026_trap', 'TW-MI': 'trashwheel_mister_2015',
             'TW-PR': 'trashwheel_mister_2015', 'TW-GW': 'trashwheel_gwynnda_2022'}
CC_OBS = {'Athi': 'athi', 'Citarum': 'citarum', 'Juan Díaz': 'juandiaz', 'Kingston': 'kingston',
          'Lat Phrao': 'latphrao', 'Portoviejo': 'portoviejo', 'Song Hong': 'songhong', 'Tijuana': 'tijuana'}


# ----------------------------------------------------------------------------------------------- series
def daily_frame(dates, rate):
    """Units of one day: date, rate (per day), valid."""
    s = pd.Series(np.asarray(rate, float), index=pd.to_datetime(dates)).sort_index()
    s = s[~s.index.duplicated()]
    full = pd.date_range(s.index.min(), s.index.max(), freq='D')
    s = s.reindex(full)
    return pd.DataFrame({'start': full, 'end': full, 'rate': s.values, 'days': 1.0})


def threerivers():
    x = pd.ExcelFile(RAW / 'datasets/threerivers/unz/S1_RMS_data.xlsx')
    out = {}
    for sid, sheet, grp in [('TR-OZ', 'RioOzama_5.5', 'Ozama'), ('TR-UM25', 'Umgeni_2.5', 'Umgeni'),
                            ('TR-UM025', 'Umgeni_0.25', 'Umgeni'), ('TR-CP', 'ChaoPhraya_55', 'ChaoPhraya')]:
        d = x.parse(sheet)
        d.columns = ['date', 'n', 'kg', 'kg25', 'kg75', 'Q']
        out[sid] = dict(group=grp, res='daily', var='items', units=daily_frame(d.date, d.n))
        out[sid + ':kg'] = dict(group=grp, res='daily', var='kg', units=daily_frame(d.date, d.kg), secondary=True)
    return out


def krake():
    k = pd.read_excel(RAW / 'datasets/krake/20250111_Data.xlsx', 'LT ML Data',
                      usecols=['Relevancy', 'Date', 'Weight_g', 'Count'])
    k = k[k.Relevancy == 1]
    g = k.groupby('Date').agg(n=('Count', 'sum'), g=('Weight_g', 'sum')).sort_index()
    end = pd.to_datetime(g.index)
    u = pd.DataFrame({'start': end - pd.Timedelta(days=13), 'end': end, 'days': 14.0})
    return {'KR': dict(group='Rhine', res='14d', var='items', units=u.assign(rate=g.n.values / 14)),
            'KR:kg': dict(group='Rhine', res='14d', var='kg', units=u.assign(rate=g.g.values / 1e3 / 14), secondary=True)}


def trashwheels():
    xls = pd.ExcelFile(RAW / 'trashwheel/Trash Wheel Collection Data.xlsx')
    out = {}
    for sid, sheet in [('TW-MI', 'Mr. Trash Wheel'), ('TW-PR', 'Professor Trash Wheel'),
                       ('TW-GW', 'Gwynnda the Good Wheel of the W')]:
        g = xls.parse(sheet, header=1)
        g = g[pd.to_numeric(g['Weight (tons)'], errors='coerce').notna() & pd.to_datetime(g['Date'], errors='coerce').notna()]
        g = g.assign(date=pd.to_datetime(g['Date']), w=g['Weight (tons)'].astype(float)).groupby('date').w.sum().sort_index()
        days, rates = [], []
        for (d0, _), (d1, w1) in zip(g.iloc[:-1].items(), g.iloc[1:].items()):
            n = (d1 - d0).days
            if n <= 0:
                continue
            for i in range(1, n + 1):
                days.append(d0 + pd.Timedelta(days=i))
                rates.append(w1 / n)
        out[sid] = dict(group='Baltimore', res='daily_spread', var='t', units=daily_frame(days, rates))
    return out


def cleancurrents():
    d = pd.read_csv(RAW / 'cleancurrents/cccdata_through2025.csv', na_values=['NA', 'N/A'])
    d['plastic_debris'] = pd.to_numeric(d.plastic_debris, errors='coerce')
    d['month'] = pd.to_datetime(d.date, format='%b %Y')
    out = {}
    for rid, g in d.dropna(subset=['plastic_debris']).groupby('river_id'):
        m = g.groupby('month').plastic_debris.sum().sort_index()
        start = m.index
        end = start + pd.offsets.MonthEnd(0)
        days = (end - start).days + 1
        u = pd.DataFrame({'start': start, 'end': end, 'days': days.astype(float), 'rate': m.values / days})
        out[f'CC-{CC_OBS[rid]}'] = dict(group=f'CC-{CC_OBS[rid]}', res='monthly', var='kg', units=u)
    return out


# ----------------------------------------------------------------------------------------------- ERA5
def era5_factors(series):
    m = pd.read_csv(REF / 'site_matches.csv', usecols=['obs_id', 'outfall_idx'])
    m = m.set_index('obs_id').outfall_idx
    obs = dict(BASIN_OBS)
    for sid in series:
        if sid.startswith('CC-'):
            key = sid[3:]
            obs[sid] = m.index[m.index.str.startswith(f'cleancurrents_{key}_')][0]
    first = {sid: int(str(m[o]).split(';')[0]) for sid, o in obs.items()}
    bm = basin_monthly(monthly_clim(), first)
    return {sid: np.asarray(v) / np.mean(v) for sid, v in bm.items()}  # R_m / mean(R), month 1..12 -> index 0..11


# ----------------------------------------------------------------------------------------------- campaigns
def series_years(u):
    """Split units into series-years (12 calendar months from the first month with data); truth per year."""
    u = u.copy()
    u['mid'] = u.start + (u.end - u.start) / 2
    u['ym'] = u.mid.dt.to_period('M')
    valid = u.rate.notna()
    first = u.loc[valid, 'ym'].min()
    last = u.loc[valid, 'ym'].max()
    out = []
    y0 = first
    while y0 + 11 <= last:
        months = pd.period_range(y0, y0 + 11, freq='M')
        uy = u[u.ym.isin(months)]
        mm = []
        for p in months:
            um = uy[(uy.ym == p) & uy.rate.notna()]
            need = 10 if (um.days == 1).all() and len(um) else 1
            if len(um) >= need:
                mm.append(np.average(um.rate, weights=um.days))
        if len(mm) >= 9:
            truth = float(np.mean(mm)) * 365.25
            out.append((str(y0), uy.reset_index(drop=True), truth, len(mm)))
        y0 = y0 + 12
    return out


def contiguous(uy, L):
    """All campaigns of L consecutive days (daily units) with all days valid; for coarse units L = unit length."""
    r = uy.rate.values
    mon = uy.mid.dt.month.values
    res = []
    for i in range(len(uy) - L + 1):
        w = r[i:i + L]
        if np.isnan(w).any():
            continue
        res.append((float(np.mean(w)), tuple(sorted(set(mon[i:i + L])))))
    return res


def multi(uy, m, L):
    """m visits of L consecutive units in distinct calendar months >= 2 months apart (circular), N_MULTI draws."""
    single = contiguous(uy, L)
    if not single:
        return []
    by_month = {}
    for rate, mons in single:
        if len(mons) == 1:
            by_month.setdefault(mons[0], []).append(rate)
    months = sorted(by_month)
    res = []
    for _ in range(N_MULTI * 5):
        if len(res) >= N_MULTI or len(months) < m:
            break
        pick = RNG.choice(months, m, replace=False)
        dif = [min(abs(a - b), 12 - abs(a - b)) for i, a in enumerate(pick) for b in pick[i + 1:]]
        if min(dif) < 2:
            continue
        rates = [by_month[p][RNG.integers(len(by_month[p]))] for p in pick]
        res.append((float(np.mean(rates)), tuple(sorted(int(p) for p in pick))))
    return res


def designs_for(res):
    if res == 'daily':
        return {'D1': 1, 'D3': 3, 'D7': 7, 'D14': 14, 'D30': 30, 'M2': ('m', 2, 1), 'M3': ('m', 3, 1)}
    if res == 'daily_spread':
        return {'D7': 7, 'D14': 14, 'D30': 30, 'M2': ('m', 2, 7), 'M3': ('m', 3, 7)}
    if res == '14d':
        return {'D14': 1, 'M2': ('m', 2, 1), 'M3': ('m', 3, 1)}
    if res == 'monthly':
        return {'D30': 1, 'M2': ('m', 2, 1), 'M3': ('m', 3, 1)}


def simulate(series, fac):
    rows = []
    for sid, s in series.items():
        base = sid.split(':')[0]
        f = fac[base]
        for year, uy, truth, nm in series_years(s['units']):
            if truth <= 0:
                print(f'  {sid} {year}: non-positive truth {truth:.3g}, dropped')
                continue
            for dz, spec in designs_for(s['res']).items():
                camps = multi(uy, spec[1], spec[2]) if isinstance(spec, tuple) else contiguous(uy, spec)
                for rate, mons in camps:
                    S = float(np.mean([f[k - 1] for k in mons]))
                    rows.append(dict(group=s['group'], series=sid, var=s['var'], secondary=s.get('secondary', False),
                                     year=year, n_months_truth=nm, design=dz, est0=rate * 365.25, S=S, truth=truth))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------- scoring
def group_medians(c, col):
    """Per group x design: median |err|, median err, within 2x/3x."""
    e = c[col]
    g = c.assign(ae=e.abs(), e=e, w2=e.abs() <= np.log10(2), w3=e.abs() <= np.log10(3))
    return g.groupby(['design', 'group']).agg(mdae=('ae', 'median'), bias=('e', 'median'), w2=('w2', 'mean'),
                                              w3=('w3', 'mean'), n=('e', 'size'))


def primary_score(gm):
    d = gm.reset_index()
    d = d[d.design.isin(PRIMARY_DESIGNS)]
    return float(d.groupby('design').mdae.median().mean())


def weighted_quantiles(c, col, qs=(0.05, 0.5, 0.95)):
    """Pooled quantiles with each group weighted equally."""
    w = 1.0 / c.groupby('group')[col].transform('size')
    o = np.argsort(c[col].values)
    v, ww = c[col].values[o], w.values[o]
    cw = np.cumsum(ww) / ww.sum()
    return [float(np.interp(q, cw, v)) for q in qs]


def main():
    series = {**threerivers(), **krake(), **trashwheels(), **cleancurrents()}
    fac = era5_factors([s for s in series if ':' not in s])
    cache = ROOT / 'data/processed/v3_C_campaigns_cache.pkl'
    if cache.exists() and '--fresh' not in sys.argv:
        c = pd.read_pickle(cache)
    else:
        c = simulate(series, fac)
        c.to_pickle(cache)
    pos = c.est0 > 0
    print('non-positive campaign estimates (counted as failures, excluded from log metrics):')
    print(c.assign(np=~pos).groupby(['series', 'design']).np.mean().unstack().round(3).fillna('').to_string())
    c = c[pos].copy()
    c['ltrue'] = np.log10(c.truth)
    c['e_C0'] = np.log10(c.est0) - c.ltrue
    c['e_C1'] = np.log10(c.est0 / c.S) - c.ltrue
    prim = c[~c.secondary]
    groups = sorted(prim.group.unique())

    # C2: k by LOGO (minimise median |error| over training groups' campaigns, groups equally weighted via group medians)
    c['e_C2'] = np.nan
    c['k_C2'] = np.nan
    ks = {}
    for g in groups:
        tr = prim[prim.group != g]
        best = min(KGRID, key=lambda k: (np.log10(tr.est0 / tr.S ** k) - tr.ltrue).abs().groupby(tr.group).median().median())
        ks[g] = best
        i = c.group == g
        c.loc[i, 'e_C2'] = np.log10(c.loc[i, 'est0'] / c.loc[i, 'S'] ** best) - c.loc[i, 'ltrue']
        c.loc[i, 'k_C2'] = best
    k_all = min(KGRID, key=lambda k: (np.log10(prim.est0 / prim.S ** k) - prim.ltrue).abs().groupby(prim.group).median().median())

    prim = c[~c.secondary]
    sc = {f: primary_score(group_medians(prim, f'e_{f}')) for f in ('C0', 'C1', 'C2')}
    base3 = 'C1' if sc['C1'] <= sc['C2'] else 'C2'
    # C3: base3 + design bias from training groups (median over training groups of their median error)
    c['e_C3'] = np.nan
    bias_all = {}
    for g in groups:
        tr = prim[prim.group != g]
        b = tr.groupby(['design', 'group'])[f'e_{base3}'].median().groupby('design').median()
        i = c.group == g
        c.loc[i, 'e_C3'] = c.loc[i, f'e_{base3}'] - c.loc[i, 'design'].map(b).fillna(0)
    prim = c[~c.secondary]
    sc['C3'] = primary_score(group_medians(prim, 'e_C3'))
    best = min(sc.values())
    chosen = next(f for f in ('C0', 'C1', 'C2', 'C3') if sc[f] <= best + 0.02)
    print('\nprimary held-out score (mean over D1,D3,D7,M2 of group-median MdAE, dex):',
          {k: round(v, 3) for k, v in sc.items()}, '-> chosen', chosen)
    print('C2 k by held-out group:', ks, '; k on all groups:', k_all)

    # scores table
    rows = []
    for f in ('C0', 'C1', 'C2', 'C3'):
        gm = group_medians(prim, f'e_{f}').reset_index()
        for dz, gd in gm.groupby('design'):
            q5, q50, q95 = weighted_quantiles(prim[prim.design == dz], f'e_{f}')
            rows.append(dict(family=f, design=dz, n_groups=len(gd), n_campaigns=int(gd.n.sum()),
                             mdae=gd.mdae.median(), bias=gd.bias.median(), within2x=gd.w2.median(),
                             within3x=gd.w3.median(), q5=q5, q50=q50, q95=q95))
    scores = pd.DataFrame(rows)
    pd.set_option('display.width', 220)
    print('\n' + scores.round(3).to_string(index=False))
    print('\nper group (chosen family):')
    print(group_medians(prim, f'e_{chosen}')[['mdae', 'bias']].unstack('design').round(2).to_string())
    print('\nsecondary (mass of TR / KRAKE), chosen family:')
    sec = c[c.secondary]
    print(group_medians(sec, f'e_{chosen}')[['mdae', 'bias']].unstack('design').round(2).to_string())

    # rule: on all groups (for application)
    fam_k = 1.0 if chosen in ('C0', 'C1') or (chosen == 'C3' and base3 == 'C1') else k_all
    if chosen == 'C0':
        fam_k = 0.0
    ecol = f'e_{chosen}'
    rule = []
    for dz in sorted(prim.design.unique()):
        p = prim[prim.design == dz]
        braw = np.log10(p.est0 / p.S ** fam_k) - p.ltrue
        b = float(braw.groupby(p.group).median().median()) if chosen == 'C3' else 0.0
        q5, q50, q95 = weighted_quantiles(p, ecol)
        rule.append(dict(family=chosen, k=fam_k, design=dz, bias_dex=b, q5=q5, q50=q50, q95=q95,
                         sigma_A=(q95 - q5) / 3.29, n_groups=p.group.nunique()))
    rule = pd.DataFrame(rule)
    print('\nrule:\n' + rule.round(3).to_string(index=False))
    c.to_csv(REF / 'annualisation_campaigns.csv.gz', index=False, compression='gzip')
    scores.to_csv(REF / 'annualisation_scores.csv', index=False)
    rule.to_csv(REF / 'annualisation_rule.csv', index=False)
    pd.DataFrame({'series': list(fac), **{f'm{m + 1}': [fac[s][m] for s in fac] for m in range(12)}}).to_csv(
        REF / 'annualisation_era5_factors.csv', index=False)


if __name__ == '__main__':
    main()
