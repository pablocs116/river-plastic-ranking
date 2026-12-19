"""Export the V3 model-vs-observation comparison as flat tables for an interactive world map.

Outputs (results/map/):
- v3_map_units.csv       one row per analysis unit in the model test: coordinates, observed and modelled
                         flux (Meijer 2021, Lebreton 2017), log10 ratios, method, tier, and a plain-language note
- v3_map_other_sites.csv measured sites that are not in the model test (item counts, no match, variants),
                         for a grey background layer

Built from the current working copy of data/reference/v3 (it does not overwrite the committed analysis
outputs). Run with the project venv: .river-env/bin/python scripts/v3_export_map_data.py
"""
from fnmatch import fnmatch
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
OUT = ROOT / 'results/map'
sys.path.insert(0, str(ROOT / 'scripts'))
import v3_other_models  # noqa: E402
from v3_revalidate import vis_out  # noqa: E402

METHOD = {
    'surface_visual': 'visual counts from a bridge, converted to mass',
    'camera': 'camera counts, converted to mass',
    'collection_surface': 'catch of a boom, trap or barrier',
    'full_width_net': 'nets across the full width',
    'multi_depth': 'nets at several depths',
    'surface_net': 'surface nets',
    'unknown': 'method not reported',
}
TIER = {'A': 'A (weighed, full-year)', 'B': 'B (converted or partial-year)', 'C': 'C (short campaign or extrapolated)'}

# hand notes for units that stand out; keyed by analysis-unit prefix (campaign) and, where needed, river
NOTES = {
    ('cleancurrents', 'Red River (Song Hong)'): 'Devices catch only part of a very large river, so the value is a floor, not the river flux. Treated as a lower bound in the fit.',
    ('cleancurrents', 'Kingston Harbour gullies'): 'Gully traps in Kingston catch part of the flow; the value is a lower bound, not the flux.',
    ('cleancurrents', 'Athi (Nairobi, Ngong)'): 'Devices in Nairobi, far upstream (the site drains ~8% of the basin), catch about 20x more than Meijer expects to reach the sea from the whole Athi. Either the model emission is too low here, or most of this plastic would be retained before the coast.',
    ('vanderwal2015_danube', None): 'Surface nets at Galati (8 days, 2014), extrapolated from a 5 cm surface layer to a yearly load. About 60x the multi-depth value of Procop 2024 at Isaccea, almost the same place: the two non-visual methods disagree with each other.',
    ('vanderwal2015_po', None): 'Surface nets at Ferrara (late May to early June 2014), extrapolated to a year. One short campaign, tier C.',
    ('procop2024_danube_ro', None): 'Multi-depth nets at Isaccea, just above the Danube delta.',
    ('pessenlehner2024_danube_at', None): 'Hainburg, Austria, ~2,000 km from the sea: plastic >5 mm, mean of 2009-2014. Large items were excluded from the mass, so it is a floor.',
    ('rimmel2016_17', 'Danube'): 'Visual counts at the Danube mouth (RIMMEL). Counts on the same river sit 0.7-2.5 dex below the net values.',
    ('schreyers2024_saigon', None): 'Visual counts in Ho Chi Minh City. Nets on the same river (van Emmerik 2026) give a value ~13x higher: the gap is the measurement method.',
    ('vanemmerik2026_estuaries', 'Saigon'): 'Nets across the Saigon in Ho Chi Minh City. ~13x the visual counts on the same river; close to Meijer.',
    ('gnann2026_cologne', None): 'Litter trap at Cologne, scaled to the surface flux of the river. The same data give 0.3 to 560 t/yr depending on the extrapolation; this is the primary one.',
    ('vanemmerik2022_rhinemeuse', 'Rhine'): 'Visual counts at Rotterdam. Nets and traps on the Rhine give 3-7x more.',
    ('pinto2023_odaw', None): 'Visual counts converted to mass in Accra. The source paper itself notes the result is 1-2 orders of magnitude below Meijer.',
    ('cordova2019_jakarta', 'Dadap'): 'Small river west of Jakarta where nets measured ~6x the Meijer estimate.',
    ('mani2026_threerivers', 'Ozama'): 'Camera counts in Santo Domingo, converted to mass; ~25x below Meijer.',
}
RIMMEL_NOTE = ('RIMMEL visual counts (2016-17) converted to yearly mass by Stibora et al. 2026. '
               'On the three rivers measured both ways (Saigon, Danube, Rhine), visual counts read 0.6-1.6 dex '
               '(4-40x) below nets and traps on the same reach (scripts/v3_redteam.py, paired contrast).')


def unit_coords(q):
    """mean site coordinate per analysis unit; multi-site observations use multi_sites.csv"""
    ms = pd.read_csv(REF / 'multi_sites.csv')
    pts = []
    for r in q.itertuples(index=False):
        if pd.notna(r.site_lat):
            pts.append((r.obs_id, r.site_lat, r.site_lon))
        else:
            pts += [(r.obs_id, m.site_lat, m.site_lon) for m in ms.itertuples() if fnmatch(r.obs_id, m.obs_pattern)]
    return pd.DataFrame(pts, columns=['obs_id', 'lat', 'lon'])


def note(r):
    k = r.analysis_unit.split('|')[0]
    hand = NOTES.get((k, r.river)) or NOTES.get((k, None))
    if not hand and k == 'rimmel2016_17':
        hand = RIMMEL_NOTE
    auto = [f'Method: {METHOD.get(r.method_class, r.method_class)}.', f'Quality tier {TIER.get(r.tier, r.tier)}.']
    if r.censored:
        auto.append('Lower bound (device catch).' if r.method_class == 'collection_surface'
                    else 'Lower bound (the source flags the value as an underestimate).')
    if pd.notna(r.upstream_area_frac) and r.upstream_area_frac < 0.5:
        auto.append(f'Site drains {r.upstream_area_frac:.0%} of the basin at the outlet.')
    if pd.notna(r.dist_to_mouth_km) and r.dist_to_mouth_km > 50:
        auto.append(f'{r.dist_to_mouth_km:,.0f} km from the mouth.')
    return ' '.join(([hand] if hand else []) + auto)


def verdict(lr):
    a = abs(lr)
    if a <= 0.3:
        return 'within 2x'
    if a <= 1.0:
        return 'within 10x'
    return 'more than 10x'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = v3_other_models.unit_table()
    q = pd.read_csv(REF / 'observations_qc.csv')
    ids = d[['analysis_unit', 'obs_ids']].assign(obs_id=d.obs_ids.str.split(';')).explode('obs_id')
    xy = ids.merge(unit_coords(q[q.obs_id.isin(ids.obs_id)]), on='obs_id').groupby('analysis_unit')[['lat', 'lon']].mean()
    d = d.join(xy, on='analysis_unit')
    d['log10_obs_over_meijer'] = np.log10(d.obs_t_yr / d.meijer_t_yr)
    d['log10_obs_over_lebreton'] = np.where(d.lebreton_t_yr > 0, np.log10(d.obs_t_yr / d.lebreton_t_yr.where(d.lebreton_t_yr > 0)), np.nan)
    d['meijer_verdict'] = d.log10_obs_over_meijer.map(verdict)
    d['direction'] = np.where(d.log10_obs_over_meijer < 0, 'model above measurement', 'model below measurement')
    d['campaign'] = d.analysis_unit.str.split('|').str[0]
    d['note'] = [note(r) for r in d.itertuples(index=False)]
    cols = ['analysis_unit', 'river', 'country', 'lat', 'lon', 'campaign', 'source_key', 'obs_ids', 'n_obs', 'method_class', 'tier',
            'censored', 'coverage', 'europe', 'dist_to_mouth_km', 'upstream_area_frac', 'obs_t_yr', 'meijer_t_yr', 'lebreton_t_yr',
            'log10_obs_over_meijer', 'log10_obs_over_lebreton', 'meijer_verdict', 'direction', 'note']
    u = d[cols].sort_values('log10_obs_over_meijer')
    u.to_csv(vis_out(OUT / 'v3_map_units.csv'), index=False, float_format='%.4g')

    rest = q[~q.obs_id.isin(ids.obs_id)].copy()
    rest = rest.merge(unit_coords(rest), on='obs_id', how='inner')
    shown = rest.analysis_unit.isin(u.analysis_unit)
    why = np.select([rest.quantity.eq('items'), rest.variant_role.ne('primary') & shown,
                     rest.variant_role.ne('primary'), rest.match_status.ne('ok')],
                    ['item counts only (no mass)', 'variant or upstream site of a unit already shown',
                     'secondary estimate (variant or upstream site); this campaign has no unit in the model test',
                     'not matched to a model outlet'],
                    'excluded from the model test')
    rest['why_not_in_test'] = why
    # value/unit are the source's raw numbers; plastic_t_yr is the harmonised, annualised plastic flux (NaN for items)
    rest['plastic_t_yr'] = rest.plastic_t_yr_ann.fillna(rest.plastic_t_yr)  # not annualised where unmatched
    keep = ['obs_id', 'river', 'country', 'lat', 'lon', 'source_key', 'method_class', 'quantity', 'value', 'unit',
            'plastic_t_yr', 'site_name', 'why_not_in_test']
    rest[keep].drop_duplicates(['obs_id', 'lat', 'lon']).to_csv(vis_out(OUT / 'v3_map_other_sites.csv'), index=False, float_format='%.5g')
    print(f'{len(u)} units ({u.lat.notna().sum()} with coordinates), {rest.obs_id.nunique()} other observations with coordinates')
    print(u.meijer_verdict.value_counts().to_string())


if __name__ == '__main__':
    main()
