"""V3 observation database schema (see V3_PLAN.md, phase L2).

Two tables, both in data/reference/v3/:
- extractions.csv : values exactly as reported by each source (hand-extracted, with page/table),
  one row per reported number. Never edit harmonised numbers by hand.
- observations.csv: built by scripts/v3_build_observations.py; adds plastic t/yr (lo, central, hi)
  and the conversion chain.
"""
EXTRACTION_COLUMNS = [
    'obs_id', 'source_key', 'river', 'country', 'site_name', 'site_lat', 'site_lon', 'coord_quality',
    'site_type',            # mouth / estuary / inland / outlet_aggregate
    'period_start', 'period_end', 'n_sampling_days',
    'method_class',         # surface_visual / surface_net / collection_surface / multi_depth / full_width_net / camera / model_estimate
    'depth_covered_m', 'width_covered_frac', 'size_cutoff_cm',
    'quantity',             # mass / items
    'value', 'value_lo', 'value_hi', 'unit',   # unit: t/day, t/yr, kg/yr, log10_kg/yr, short_ton/yr, items/h ...
    'material',             # plastic / all_litter
    'plastic_mass_frac',    # if material == all_litter and a fraction is reported in the same source
    'mass_estimator',       # weighed / category_mean / category_median / harmonised_<source>
    'capture_device_lower_bound',  # y/n
    'extrapolation',        # free text: how the source scaled up (width, depth, discharge, population)
    'comparable_to_visual', # y/n: is this variant comparable to surface visual counts (same extrapolation logic)?
    'paired_method_group',  # same river, different methods
    'campaign_id',          # same field campaign reported by several sources (keep one per campaign in analysis)
    'in_meijer_si',         # y / river / n
    'source_doi', 'page_table', 'verification',  # verification: full_text / data_file / abstract / manual_pending
    'extracted_by', 'notes',
]

OBS_EXTRA = ['plastic_t_yr', 'plastic_t_yr_lo', 'plastic_t_yr_hi', 'conversion']

METHOD_CLASSES = {'surface_visual', 'surface_net', 'collection_surface', 'multi_depth', 'full_width_net',
                  'camera', 'model_estimate', 'unknown'}
