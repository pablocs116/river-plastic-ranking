# Agent pack: V3 river-plastic observations (model-blinded)

Built by `scripts/v3_make_agent_pack.py` from the V3 database. Pablo regenerates it after each database change.
What to do is described in `v3_conversion_subproject_brief.md`; read its **section 0 (Access rules)** first.

## Rules (short version)

- Do **not** open the project's GitHub repository or its Zenodo release. Both contain model values.
- Do **not** look up Meijer 2021, Lebreton 2017 or any other model's value for any river, and do not record a
  model value quoted in a paper.
- Work from these files and the primary literature (the DOIs in `sources.csv`).
- Deliver CSV or Markdown files to Pablo. Never commit or edit the repository.

## Files

- `observations_blinded.csv`: one row per observation (219). Key columns:
  - **Identity:** `obs_id`, `source_key`, `campaign_id`, `river`, `country`.
  - **Site:** `site_name`, `site_lat`, `site_lon`, `coord_quality`, `site_type`. Empty coordinates mark a
    Workstream A target.
  - **Method:** `method_class`, `width_covered_frac`, `depth_covered_m`, `size_cutoff_cm`, `mass_estimator`,
    `capture_device_lower_bound` (y = lower bound).
  - **Value as reported:** `value`, `value_lo`, `value_hi`, `unit`, `quantity` (mass or items), `material`.
  - **Harmonised:** `plastic_t_yr`, ranges, `plastic_t_yr_ann`, `season_factor_era5`, `mass_basis`
    (weighed or converted).
  - **River network** (HydroRIVERS, not a model): `site_HYRIV_ID`, `site_upland_km2`, `site_dist_to_mouth_km`,
    `upstream_area_frac`, `snap_km`, `match_status`.
  - **Status:** `currently_usable` (y = already in the test set), `variant_role`, `tier`, `analysis_unit`
    (campaign|opaque unit code).
- `sources.csv`: citation, DOI and licence for each `source_key`.

## Current targets

- **Workstream A:** rows with `match_status = no_coordinates`.
- **Workstreams B and C:** primary rows (`variant_role = primary`) with `quantity = items`.
- Rows with `match_status = excluded` (delta, distributary and sub-resolution channel sites) are out of scope.
