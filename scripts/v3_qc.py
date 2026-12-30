"""V3 phases L2 (rest) and L3 (quality): annualise, deduplicate, tier and weight the observations.

Inputs : data/reference/v3/observations.csv (scripts/v3_build_observations.py)
         data/reference/v3/site_matches.csv (scripts/v3_match_sites.py)
Output : data/reference/v3/observations_qc.csv  (observations + the columns below)

Columns added
- months_sampled, coverage     full_year (>= 12 calendar months), partial (3-11), snapshot (< 3),
                               compiler_annualised (Stibora 2026: values already harmonised to a year by the compiler)
- season_factor_era5           for partial/snapshot mass observations: mean ERA5-Land basin runoff in the sampled
                               calendar months / mean over 12 months (2015-2025 climatology, basin of the matched
                               outfall; same method as V2 red-team 1, scripts/v2_seasonality_checks2.py). 1 otherwise.
                               Assumes flux ~ runoff (k = 1), as V2.
- plastic_t_yr_ann (+ _lo/_hi) plastic_t_yr / season_factor_era5
- mass_basis                   weighed / converted (items x item mass, incl. compiler harmonisation) / items_only
- tier                         A: full year and weighed mass; B: full year with converted mass, or >= 3 months,
                               or compiler-annualised; C: snapshot or items only          (V3_PLAN L3)
- sigma_obs_dex                log10(hi/lo)/2 from reported bounds (V2 definition); else, in multi-year series
                               (>= 3 calendar years), the interannual SD of log10 values; else the median of the
                               tier's bounded observations (fallback: V2 median 0.64 dex if < 3); floor 0.1 dex
- site_type_checked            mouth (<= 15 km from the HydroRIVERS outlet) / inland, from the match
- meijer_overlap               same_campaign (Meijer 2021 SI used this campaign) / same_river (other campaign) / none
- variant_role                 primary / variant (other extrapolation or re-harmonisation of the same data) /
                               upstream_site (same campaign, outfall and period, a site further upstream; ties in
                               upstream area broken by the reported site type, mouth first)
- analysis_unit                campaign_id|outfall_idx: multi-year series are aggregated per unit in L4
- model_test                   y if usable for a Meijer comparison: matched, primary, mass, plastic value present
- visibility_rule, plastic_t_yr_ann(_lo/_hi)_vis
                               Workstream E: the current rule of scripts/v3_visibility_correction.py applied to
                               surface_visual and camera rows (others unchanged). Not used unless V3_VISIBILITY is set.
Run:  .river-env/bin/python scripts/v3_qc.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
from v2_seasonality_checks2 import basin_monthly, monthly_clim  # noqa: E402
import v3_visibility_correction as vc  # noqa: E402

REF = ROOT / 'data/reference/v3'
MOUTH_KM = 15.0
SIGMA_FALLBACK = 0.64
SIGMA_MIN = 0.1  # floor: no observation is treated as more precise than +/- 26 %  # V2: median stated precision of Meijer S3 observations (s3_obs_precision.csv)
# variants: same data, other extrapolation or a re-harmonisation; the primary is named in the reason
VARIANTS = {
    'gnann2026_trap': 'raw trap catch (0.8 m depth, trap width only); primary = surface flux (M3: comparable to visual counts)',
    'gnann2026_linear': 'top-layer concentration spread over the full depth; primary = gnann2026_surface',
    'gnann2026_weighted': 'linear x vertical factor 1.5; primary = gnann2026_surface',
    'gnann2026_northsea': 'further per-capita scale-up to the North Sea; primary = gnann2026_surface',
    'haberstroh2021_up': 'same 2019 campaign as mekong2023 (van Emmerik 2023), ~60x higher, unreconciled; primary = mekong2023 rows',
    'haberstroh2021_down': 'same 2019 campaign as mekong2023, unreconciled; primary = mekong2023 rows',
    'haberstroh2021_bassac': 'same 2019 campaign as mekong2023, unreconciled; primary = mekong2023 rows',
    'haberstroh2021_tonlesap': 'same 2019 campaign as mekong2023, unreconciled; primary = mekong2023 rows',
    'pinto2024_odaw_bridge7': '3 of the 35 days of pinto2024b_odaw_bridge7 (same bridge, full year; addendum R6); primary = pinto2024b_odaw_bridge7',
    'vanthi2024_longbien': 'Hong branch downstream of the Hong-Duong bifurcation; primary = vanthi2024_nhattan (total upstream of the split)',
    'meijer2020_motagua_meijer_si': 'Meijer 2021 SI annualisation (7 months x 12/7, incl. the inconsistent January); primary = meijer2020_motagua_morales (May-Oct mean, ERA5-annualised)',
    'pinheiro2025_portoviejo_paper': 'paper value (6.2 t/2 yr) not reproducible from the EIDC data; primary = pinheiro2025_portoviejo_2022 (weighed categories, 2022)',
    'pessenlehner2024_aschach': 'total plastic incl. microplastic (250-500 um nets); primary = pessenlehner2024_aschach_gt5mm (>5 mm)',
    'pessenlehner2024_hainburg': 'total plastic incl. microplastic (250-500 um nets); primary = pessenlehner2024_hainburg_gt5mm (>5 mm, the macro-comparable size class)',
    'vanthi2024_dongtru': 'Duong distributary branch; primary = vanthi2024_nhattan (total upstream of the split)',
}
# upstream sites whose downstream partner (same bridge survey) was replaced by a longer record: they stay upstream (addendum R6)
UPSTREAM = {k: 'pinto2024b_odaw_bridge7' for k in ('pinto2024_odaw_nonurban', 'pinto2024_odaw_urban', 'pinto2024_odaw_bridge6')}
REHARMONISED = {'vanemmerik2022_rhinemeuse': 'stibora2026'}  # campaign -> source whose rows are re-harmonisations


def months_between(a, b):
    if pd.isna(a) or pd.isna(b):
        return []
    a, b = pd.Period(str(a)[:7], 'M'), pd.Period(str(b)[:7], 'M')
    return [p.month for p in pd.period_range(a, b, freq='M')]


def main():
    o = pd.read_csv(REF / 'observations.csv')
    m = pd.read_csv(REF / 'site_matches.csv')
    d = o.merge(m.drop(columns=['river', 'country']), on='obs_id', how='left', validate='1:1')

    # coverage
    ms = [months_between(a, b) for a, b in zip(d.period_start, d.period_end)]
    d['months_sampled'] = [','.join(map(str, sorted(set(x)))) for x in ms]
    nm = np.array([len(set(x)) for x in ms])
    d['coverage'] = np.where(nm >= 12, 'full_year', np.where(nm >= 3, 'partial', 'snapshot'))
    d.loc[d.source_key == 'stibora2026', 'coverage'] = 'compiler_annualised'

    # seasonal correction (ERA5 runoff, basin of the first matched outfall)
    d['season_factor_era5'] = 1.0
    need = d.coverage.isin(['partial', 'snapshot']) & (d.quantity == 'mass') & d.outfall_idx.notna()
    if need.any():
        g = monthly_clim()
        first = d.loc[need, 'outfall_idx'].astype(str).str.split(';').str[0].astype(int)
        bm = basin_monthly(g, dict(zip(d.loc[need, 'obs_id'], first)))
        for i in d.index[need]:
            v = bm[d.at[i, 'obs_id']]
            mon = sorted(set(ms[i]))
            d.at[i, 'season_factor_era5'] = float(np.mean([v[k - 1] for k in mon]) / v.mean())
    d.loc[d.coverage.isin(['partial', 'snapshot']) & d.outfall_idx.isna(), 'season_factor_era5'] = np.nan
    for c in ('', '_lo', '_hi'):
        d[f'plastic_t_yr_ann{c}'] = d[f'plastic_t_yr{c}'] / d.season_factor_era5

    # mass basis and tier
    me = d.mass_estimator.fillna('').str.lower()
    d['mass_basis'] = np.where(d.quantity == 'items', 'items_only',
                               np.where(me.str.startswith('weighed') | me.str.startswith('volume x density'), 'weighed', 'converted'))
    full = d.coverage == 'full_year'
    d['tier'] = np.where(full & (d.mass_basis == 'weighed'), 'A',
                         np.where((d.mass_basis != 'items_only') & (full | d.coverage.isin(['partial', 'compiler_annualised'])), 'B', 'C'))

    # precision: reported bounds; else, for multi-year series (>= 3 years), the interannual SD of log10 values in the
    # analysis unit (precision of one year as an estimate of the long-term mean); else the tier median
    d['analysis_unit'] = d.campaign_id.astype(str) + '|' + d.outfall_idx.astype(str)
    lo, hi = d.plastic_t_yr_lo, d.plastic_t_yr_hi
    ok = (lo > 0) & (hi > lo)
    d['sigma_obs_dex'] = np.where(ok, np.maximum(np.log10(hi / lo) / 2, SIGMA_MIN), np.nan)
    d['sigma_source'] = np.where(ok, 'reported bounds', '')
    val = d.plastic_t_yr.where(d.plastic_t_yr > 0, d.all_litter_t_yr.where(d.all_litter_t_yr > 0))
    series = d.coverage.eq('full_year') & d.period_start.astype(str).str.match(r'^\d{4}-01') & val.notna()
    sd = np.log10(val[series]).groupby(d.analysis_unit[series]).agg(['std', 'size'])
    sd = sd[sd['size'] >= 3]['std']
    k = ~ok & series & d.analysis_unit.isin(sd.index)
    d.loc[k, 'sigma_obs_dex'] = np.maximum(d.loc[k, 'analysis_unit'].map(sd), SIGMA_MIN)
    d.loc[k, 'sigma_source'] = 'interannual SD of log10 in the series'
    ok = d.sigma_obs_dex.notna()
    for t in 'ABC':
        k = (d.tier == t) & (d.sigma_source == 'reported bounds')
        fill = float(d.loc[k, 'sigma_obs_dex'].median()) if k.sum() >= 3 else SIGMA_FALLBACK
        sel = (d.tier == t) & ~ok
        d.loc[sel, 'sigma_obs_dex'] = fill
        d.loc[sel, 'sigma_source'] = f'tier {t} median ({k.sum()} bounded obs)' if k.sum() >= 3 else 'V2 fallback 0.64 dex'

    # site type from the river network
    dist = d.site_dist_to_mouth_km
    d['site_type_checked'] = np.where(dist.isna(), '', np.where(dist <= MOUTH_KM, 'mouth', 'inland'))
    # Stibora 2026 SI rows carry no country: take it from the matched Meijer outfall
    d['country'] = d.country.fillna(d.outfall_country)

    # overlap with Meijer 2021 and within-database duplicates
    d['meijer_overlap'] = d.in_meijer_si.map({'y': 'same_campaign', 'river': 'same_river'}).fillna('none')
    d['variant_role'], d['variant_note'] = 'primary', ''
    for oid, why in VARIANTS.items():
        d.loc[d.obs_id == oid, ['variant_role', 'variant_note']] = ['variant', why]
    for oid, top in UPSTREAM.items():
        d.loc[d.obs_id == oid, ['variant_role', 'variant_note']] = ['upstream_site', f'primary = {top} (further downstream)']
    for camp, src in REHARMONISED.items():
        k = (d.campaign_id == camp) & (d.source_key == src)
        d.loc[k, ['variant_role', 'variant_note']] = ['variant', f're-harmonisation by {src}; primary = original source rows']
    # several sites of one campaign on one outfall in the same period: the most downstream site is primary
    k = (d.variant_role == 'primary') & d.outfall_idx.notna()
    for _, gr in d[k].groupby(['campaign_id', 'outfall_idx', 'period_start']):
        if gr.obs_id.nunique() > 1:
            rank = gr.site_type.map({'mouth': 3, 'mouth?': 3, 'estuary': 2, 'inland': 1}).fillna(0)
            top = gr.assign(_r=rank).sort_values(['site_upland_km2', '_r']).index[-1]  # larger basin, then reported mouth
            for i in gr.index.drop(top):
                d.loc[i, ['variant_role', 'variant_note']] = ['upstream_site', f'primary = {d.at[top, "obs_id"]} (further downstream)']
    d['model_test'] = np.where(d.match_status.isin(['ok', 'ok_multi']) & (d.variant_role == 'primary')
                               & (d.mass_basis != 'items_only') & d.plastic_t_yr_ann.notna(), 'y', 'n')
    # Workstream E hook: add visibility_rule and plastic_t_yr_ann(_lo/_hi)_vis (current rule of
    # scripts/v3_visibility_correction.py). Only new columns; the analysis stays uncorrected unless V3_VISIBILITY is set.
    v = vc.apply(d)
    for c in ['visibility_rule'] + [c + '_vis' for c in vc.COLS if c + '_vis' in v.columns]:
        d[c] = v[c]

    d.to_csv(REF / 'observations_qc.csv', index=False)
    pd.set_option('display.width', 220)
    print(f'{len(d)} observations; tiers {d.tier.value_counts().to_dict()}; coverage {d.coverage.value_counts().to_dict()}')
    print(f'meijer_overlap {d.meijer_overlap.value_counts().to_dict()}; variant_role {d.variant_role.value_counts().to_dict()}')
    t = d[d.model_test == 'y']
    print(f'model_test = y: {len(t)} obs, {t.analysis_unit.nunique()} analysis units, {t.river.nunique()} rivers, '
          f'{t.country.nunique()} countries; by tier {t.tier.value_counts().to_dict()}; lower bounds {int((t.capture_device_lower_bound == "y").sum())}')
    sc = d[d.season_factor_era5.ne(1.0)][['obs_id', 'months_sampled', 'season_factor_era5', 'plastic_t_yr', 'plastic_t_yr_ann']]
    print('\nseasonal correction:\n' + sc.round(2).to_string(index=False))
    print('\nsigma_obs by tier:\n' + d.groupby(['tier', 'sigma_source']).sigma_obs_dex.agg(['size', 'median']).round(2).to_string())
    mis = d[(d.site_type_checked != '') & d.site_type.isin(['mouth', 'mouth?', 'estuary']) & (d.site_type_checked == 'inland')]
    print('\nreported mouth/estuary but > 15 km from the outlet:\n' + mis[['obs_id', 'site_type', 'site_dist_to_mouth_km']].round(1).to_string(index=False))


if __name__ == '__main__':
    main()
