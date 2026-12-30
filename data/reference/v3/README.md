# Harmonised river macroplastic flux observations (V3 database)

A database of **measured** river plastic fluxes (mass or items per time at a known site), compiled from the
literature and open datasets, harmonised to plastic tonnes per year, matched to the river network and to the
Meijer et al. (2021) river outfalls, and quality-controlled for model validation.

- 239 observations from 39 sources, 104 rivers in 36 countries
  (tiers: A 71, B 54, C 114; 95 weighed mass, 60 mass converted from counts, 84 items-only).
- 89 observations (66 independent analysis units, 26 countries) are flagged for comparison with the
  Meijer et al. (2021) model (`model_test == "y"`).
- The 60 item-count rows are converted to plastic mass with pre-registered rules in `conversion/`
  (`item_rows_harmonised.csv`); 32 of their analysis units serve as a sensitivity set. Changes: `CHANGELOG.md`.
- Every value is traceable to a page, table or dataset of its source (`page_table`, `source_doi`) and was
  re-located automatically in the source text (`audit_extractions.csv`).

Part of the project https://github.com/pablocs116/river-plastic-ranking (V3, `V3_PLAN.md`, `DEV_NOTES.md`).

## Files

| file | content |
|---|---|
| `observations_qc.csv` | **Main table.** One row per observation, with harmonised flux, network match, seasonal annualisation, quality tier, uncertainty and model-test flags. |
| `extractions.csv` | Values **as reported** by each source (unit, bounds, method, page/table). Hand-entered; everything downstream is computed. |
| `observations.csv` | `extractions.csv` plus rows generated from open datasets (Clean Currents, Baltimore Trash Wheels), converted to t/yr. |
| `site_matches.csv` | HydroRIVERS snap of each site, route to the outlet, matched Meijer outfall(s) and their emission. |
| `multi_sites.csv` | Sub-site coordinates for observations that cover several outlets or devices. |
| `site_match_overrides.csv` | Manual match decisions (exclusions, confirmed snaps) with reasons. |
| `sources.csv` | Full citation, DOI, number of observations and terms of use per source. |
| `lit_candidates.csv` | Literature screening: every candidate study with status (extracted / to_extract / rejected) and reason. |
| `audit_extractions.csv` | Where each reported number was found in its source text (body / converted / checked by hand). |
| `manual_findings.csv` | Record of steps that needed a human (paywalled papers, figure reading, coordinates). |
| `conversion/item_rows_harmonised.csv` | The 60 item-count rows converted to plastic t/yr: annualisation C3 x plastic share P x item mass 17.1 g x visibility 1.33 (visual rows only), with combined uncertainty and 5–95 % range. |
| `conversion/annualised_C.csv`, `annualisation_rule.csv` | Annualisation of item counts and mass snapshots (Workstream C): campaign design, factors, sigma_A; the validated rule table. |
| `conversion/item_mass_reference_v2.csv`, `item_mass_applied_B_v2.csv` | Paired count-and-weight studies behind the item mass rule (Workstream B v2) and the values applied per row. |
| `conversion/surface_depth_pairs.csv` | Paired surface / depth-resolved sampling behind the visibility factor (Workstream E). |
| `conversion/preregistrations/` | The frozen pre-registrations and final reports of the three rules. |

## Key columns of `observations_qc.csv`

**As reported** (from `extractions.csv`)

| column | meaning |
|---|---|
| `obs_id`, `source_key`, `campaign_id` | observation, source (see `sources.csv`) and field campaign |
| `river`, `country`, `site_name`, `site_lat`, `site_lon`, `coord_quality` | site; WGS84; how the coordinates were obtained |
| `site_type` | as described by the source: mouth / estuary / inland (`?` = unclear) |
| `period_start`, `period_end`, `n_sampling_days` | measurement period |
| `method_class` | `surface_visual` (visual counts from bridges), `camera`, `surface_net`, `full_width_net`, `multi_depth` (nets at several depths), `collection_surface` (booms, barges, trash wheels, interceptors), `unknown` |
| `depth_covered_m`, `width_covered_frac`, `size_cutoff_cm` | sampled part of the cross-section, smallest item size |
| `quantity`, `value`, `value_lo`, `value_hi`, `unit`, `material` | reported number(s); `material` = plastic or all_litter |
| `plastic_mass_frac`, `mass_estimator` | plastic share applied to all-litter values; how mass was obtained (weighed, or counts x item mass) |
| `capture_device_lower_bound` | `y` = device catch or partial-width net: a lower bound on the river flux |
| `extrapolation`, `comparable_to_visual`, `paired_method_group` | how the source scaled up; groups of observations of the same river by different methods |
| `in_meijer_si` | `y` = same data as a Meijer et al. (2021) validation value; `river` = same river, other campaign |
| `source_doi`, `page_table`, `verification`, `notes` | provenance |

**Harmonised and quality-controlled**

| column | meaning |
|---|---|
| `plastic_t_yr`, `plastic_t_yr_lo`, `plastic_t_yr_hi`, `conversion` | reported value converted to plastic tonnes per year for the measured period |
| `months_sampled`, `coverage` | calendar months covered; `full_year` / `partial` / `snapshot` / `compiler_annualised` |
| `season_factor_era5`, `plastic_t_yr_ann(_lo/_hi)` | annualised flux: partial-year values divided by the basin's ERA5-Land runoff share of the sampled months |
| `mass_basis` | `weighed`, `converted` (counts x item mass) or `items_only` |
| `tier` | **A** full year and weighed mass; **B** full year with converted mass, or partial year (>= 3 months), or compiler-annualised; **C** snapshot or items only |
| `sigma_obs_dex`, `sigma_source` | observation uncertainty (log10 units): from reported bounds, else interannual SD of a series, else the tier median; floor 0.1 |
| `match_status`, `match_rule`, `match_note` | `ok`, `ok_multi`, `excluded` (with reason), `no_coordinates`, `larger_river_nearby` |
| `site_HYRIV_ID`, `site_upland_km2`, `site_dist_to_mouth_km`, `snap_km` | HydroRIVERS reach of the site |
| `outlet_HYRIV_ID`, `outlet_upland_km2`, `upstream_area_frac` | outlet reached by following `NEXT_DOWN`; share of the outlet's upland area above the site |
| `outfall_idx`, `n_outfalls`, `meijer_ton_yr` | Meijer et al. (2021) outfall(s) matched to the outlet and their summed emission (t/yr) |
| `site_type_checked` | mouth if <= 15 km from the outlet along the network, else inland |
| `meijer_overlap` | `same_campaign`, `same_river` or `none` |
| `variant_role`, `variant_note` | `primary`; `variant` (same data, other extrapolation or re-harmonisation); `upstream_site` (other site of the same campaign on the same outfall) |
| `analysis_unit` | campaign x outfall set: observations of one unit are not independent |
| `model_test` | `y` = usable for a comparison with Meijer et al. (2021): mass, matched, primary |
| `visibility_rule`, `plastic_t_yr_ann_vis` (+ `_lo_vis`, `_hi_vis`) | Workstream E visibility correction (submerged load missed by surface counts): `plastic_t_yr_ann` of `surface_visual` and `camera` rows x1.33 (lo x1.00, hi x1.60; rule `E0_mass_v2`, `scripts/v3_visibility_correction.py`); other rows unchanged and `visibility_rule` empty. The primary analysis of the accompanying paper uses these columns; the uncorrected columns are kept |

## Methods in brief

1. **Search and screening** (`lit_candidates.csv`): studies 2014–2026 reporting a river plastic flux at a known
   site, any method; model-only estimates excluded or tagged.
2. **Extraction** (`extractions.csv`): values as printed, with bounds, method, size cut-off, sampled fraction of
   the cross-section, mass estimator and page/table. Unit and plastic-share conversion is code, not hand-edited.
3. **Matching** (`site_matches.csv`): site -> nearest HydroRIVERS reach -> outlet -> Meijer outfall(s) within the
   outlet's delta; multi-outlet observations sum their outfalls. Sites above large multi-mouth deltas (Mekong at
   Phnom Penh, Red River at Hanoi) and basins below HydroRIVERS resolution are excluded from the model test.
4. **QC** (`observations_qc.csv`): seasonal annualisation, tiers, uncertainty, overlap with Meijer's own
   validation data, variants and upstream sites.
5. **Audit** (`audit_extractions.csv`): every reported number re-located in the source text; no value is taken
   from an abstract alone.

## Known limitations

- Methods differ strongly: on the same river, surface visual counts are ~4-40x lower than net or trap estimates
  (Rhine 4x, Saigon 13x, lower Danube 40x). Use `method_class` and `mass_basis`; do not pool methods without a method term.
- Device catches (`capture_device_lower_bound == "y"`) are lower bounds; treat them as censored.
- Most tropical "mass" values are counts converted with item masses; weighed tropical fluxes are few. Item mass is
  the largest single conversion uncertainty (typical error x3).
- European observations are dominated by one visual-counting programme (RIMMEL, via Stibora et al. 2026).
- Baltimore Trash Wheel rows are all-litter without a plastic share and are not in the model test.
- Some coordinates are approximate (`coord_quality`); multi-site observations use `multi_sites.csv`.

## Reproducing

The CSVs are produced by scripts in the project repository (run with Python 3.10 and `requirements.txt`):
`v3_build_observations.py` -> `v3_match_sites.py` -> `v3_qc.py` (which also applies `v3_visibility_correction.py` for the `*_vis` columns) -> `v3_audit_extractions.py`.
The conversions in `conversion/`: `v3_C_apply.py` (annualisation) and `v3_item_rows_table.py` (item rows to mass);
the fitting scripts of each rule are in the project repository (`scripts/v3_C_*`, `docs/v3_conversion/workstreamB/`, `scripts/v3_E_*`).
Matching needs HydroRIVERS and the Meijer et al. (2021) outfall data (Zenodo 10.5281/zenodo.20793131);
the source PDFs are not redistributed.

## Licence and citation

Cite as: Cabriada Sierra, P. (2026). *Harmonised river macroplastic flux observations (V3 database)* (v3.1.0)
[Data set]. Zenodo. https://doi.org/10.5281/zenodo.25418308 (v3.0.0: https://doi.org/10.5281/zenodo.24983625)

Database: **CC BY 4.0**. The values are factual data from the cited sources; please also cite the original
studies (`sources.csv`), in particular when using single rivers. Data reused under their own terms: Clean Currents
Coalition (CC BY 4.0), van Thi et al. 4TU dataset (CC0), Meijer et al. (2021) outfall emissions, HydroRIVERS
(Lehner & Grill 2013), ERA5-Land (Copernicus).
