"""V3 phase L2: build the harmonised observation table.

Inputs
- data/reference/v3/extractions.csv   values as reported (hand-extracted, page/table given)
- data/raw/v3/manual/trashwheel/Trash Wheel Collection Data.xlsx  official Waterfront Partnership of Baltimore
  dumpster log (to Oct 2026; supplied by the user 2026-12-08). Unit = US short tons: WPB 2026 Annual Report p.28
  '383 tons (more than 767,000 pounds)' = 2,000 lb/ton.
Output
- data/reference/v3/observations.csv : extractions + trash-wheel annual rows, with
  all_litter_t_yr, plastic_t_yr (+ lo/hi) and the conversion chain. Nothing is hand-edited here.
Run:  .river-env/bin/python scripts/v3_build_observations.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.v3.schema import EXTRACTION_COLUMNS, METHOD_CLASSES  # noqa: E402

REF = ROOT / 'data/reference/v3'
SHORT_TON_T = 0.907185
# Trash Wheel locations (approximate, wheel at the outfall; verify in L3 geocoding)
WHEELS = {
    'Mister Trash Wheel': ('Jones Falls', 39.2847, -76.6062, 'y'),
    'Professor Trash Wheel': ('Harris Creek', 39.2783, -76.5716, 'n'),
    'Gwynnda Trash Wheel': ('Gwynns Falls', 39.2650, -76.6446, 'n'),
}
FIRST_FULL_YEAR = {'Mister Trash Wheel': 2015, 'Professor Trash Wheel': 2017, 'Gwynnda Trash Wheel': 2022}
LAST_FULL_YEAR = 2025
SHEETS = {'Mister Trash Wheel': 'Mr. Trash Wheel', 'Professor Trash Wheel': 'Professor Trash Wheel',
          'Gwynnda Trash Wheel': 'Gwynnda the Good Wheel of the W'}


def trashwheel_rows():
    xls = pd.ExcelFile(ROOT / 'data/raw/v3/manual/trashwheel/Trash Wheel Collection Data.xlsx')
    rows = []
    # Captain Trash Wheel (Masonville Cove) is skipped: not a river outfall, few dumpsters per year
    for name, sheet in SHEETS.items():
        g = xls.parse(sheet, header=1)
        # keep dated dumpster rows only: each sheet ends with an undated grand-total row (would double-count)
        g = g[pd.to_numeric(g['Weight (tons)'], errors='coerce').notna() & pd.to_numeric(g['Year'], errors='coerce').notna()].copy()
        g['Weight'] = g['Weight (tons)'].astype(float)
        g['Year'] = g['Year'].astype(int)
        river, lat, lon, inm = WHEELS[name]
        for yr, gy in g.groupby('Year'):
            if yr < FIRST_FULL_YEAR[name] or yr > LAST_FULL_YEAR:
                continue
            r = {c: '' for c in EXTRACTION_COLUMNS}
            r.update(campaign_id='trashwheel_baltimore', obs_id=f'trashwheel_{name.split()[0].lower()}_{yr}', source_key='trashwheel_wpb',
                     river=river, country='USA', site_name=f'{name}, Baltimore Inner Harbor', site_lat=lat, site_lon=lon,
                     coord_quality='approximate (manual check)', site_type='mouth', period_start=f'{yr}-01-01',
                     period_end=f'{yr}-12-31', n_sampling_days=365, method_class='collection_surface', quantity='mass',
                     value=round(gy.Weight.sum(), 2), unit='ton/yr (US short ton)', material='all_litter',
                     mass_estimator='weighed (per dumpster)', capture_device_lower_bound='y',
                     extrapolation='none: sum of dumpster weights in the calendar year', comparable_to_visual='n',
                     paired_method_group='JONESFALLS' if river == 'Jones Falls' else '', in_meijer_si=inm,
                     source_doi='Waterfront Partnership of Baltimore, Trash Wheel Collection Data.xlsx (Healthy Harbor)',
                     page_table=f'sheet {sheet!r}, column Weight (tons)', verification='data_file',
                     extracted_by='scripts/v3_build_observations.py',
                     notes=f'{len(gy)} dumpsters; weight = all litter + debris (incl. organics); plastic mass share not published '
                           '(item counts are paddle/bushel sample estimates); rainfall per month in the same file')
            rows.append(r)
    return pd.DataFrame(rows, columns=EXTRACTION_COLUMNS)


def to_t_yr(v, unit):
    if v is None or v == '' or (isinstance(v, float) and np.isnan(v)):
        return np.nan
    v = float(v)
    if unit == 't/day':
        return v * 365.25
    if unit == 't/yr':
        return v
    if unit == 'kg/day':
        return v * 365.25 / 1e3
    if unit == 'kg/yr':
        return v / 1e3
    if unit == 'log10_kg/yr':
        return 10 ** v / 1e3
    if unit == 'ton/yr (US short ton)':
        return v * SHORT_TON_T
    raise ValueError(f'unknown unit {unit}')


def main():
    ex = pd.read_csv(REF / 'extractions.csv')
    df = pd.concat([ex, trashwheel_rows()], ignore_index=True)
    bad = set(df.method_class) - METHOD_CLASSES
    assert not bad, f'unknown method classes {bad}'
    assert df.obs_id.is_unique, 'duplicate obs_id'
    out = []
    for _, r in df.iterrows():
        lo, hi = to_t_yr(r.value_lo, r.unit), to_t_yr(r.value_hi, r.unit)
        c = to_t_yr(r.value, r.unit)
        if np.isnan(c) and not np.isnan(lo) and not np.isnan(hi):
            c = float(np.sqrt(lo * hi))  # geometric mid-point of a reported range
        conv = [f'{r.unit} -> t/yr']
        allit = np.nan
        if r.material == 'all_litter':
            allit = c
            f = r.plastic_mass_frac
            if pd.notna(f) and f != '':
                f = float(f)
                c, lo, hi = c * f, lo * f, hi * f
                conv.append(f'x plastic mass fraction {f}')
            else:
                c = lo = hi = np.nan
                conv.append('plastic fraction unknown: plastic_t_yr left empty')
        out.append(dict(all_litter_t_yr=allit, plastic_t_yr=c, plastic_t_yr_lo=lo, plastic_t_yr_hi=hi,
                        conversion='; '.join(conv)))
    obs = pd.concat([df.reset_index(drop=True), pd.DataFrame(out)], axis=1)
    obs.to_csv(REF / 'observations.csv', index=False)
    pd.set_option('display.width', 220)
    print(f'{len(obs)} observations, {obs.river.nunique()} rivers, sources: {obs.source_key.value_counts().to_dict()}')
    print(obs.groupby('method_class').size().to_string())
    show = obs[obs.source_key != 'stibora2026'][['obs_id', 'method_class', 'all_litter_t_yr', 'plastic_t_yr', 'plastic_t_yr_lo', 'plastic_t_yr_hi']]
    print(show.round(1).to_string(index=False))


if __name__ == '__main__':
    main()
