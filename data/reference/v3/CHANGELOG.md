# Changelog — Harmonised river macroplastic flux observations (V3 database)

## Unreleased

- New source: Hagenbeek et al. 2026 (Chao Phraya, 4 Bangkok bridges, March-April 2025, item counts; 4 observations, one in
  the item sensitivity set). 223 observations, 35 sources. The model-test subset is unchanged (89 observations, 66 units).
  Decisions and results: `docs/v3_conversion/R4_hagenbeek2026_addendum.md` in the project repository.
- New source: ISPRA 2024 (Quaderni ISPRA - Ricerca marina 19/2024; 12 Italian rivers, June 2022 - May 2023, item counts; 12
  observations, 10 in the item sensitivity set; Tiber and Po kept in the database but excluded from the test). 235
  observations, 36 sources, 103 rivers. The model-test subset is unchanged. Decisions and results:
  `docs/v3_conversion/R5_ispra2024_addendum.md`.
- New sources (addendum R6): Tiber, both mouths (2021-22), Aarhus boom (2021 and 2024 campaigns), Odaw bridge 7 over a full
  year (4TU; replaces the December 2021 value, which becomes a variant). 239 observations, 39 sources, 104 rivers. The
  model-test subset is unchanged.
- Correction: the three `vanthi2024` rows (Red River) no longer claim full width; they are marked as lower bounds. Values and
  the model test do not change (the rows were already excluded).
- The visibility factor 1.33 is applied only to visual and camera item rows (no older value changes).
- New table `R6_delta_units.csv` (project repository): Mekong, Red River and Po against the sum of all model outfalls of the delta.
  Decisions and results: `docs/v3_conversion/R6_new_rivers_deltas_addendum.md`.

## v3.1.0 (2026-12-19), DOI 10.5281/zenodo.25418308

**Observations.** 219 observations (was 166) from 34 sources (was 22), 94 rivers (76), 35 countries (30).
Model-test subset: 89 observations in 66 independent analysis units (was 80 / 59).

New sources: van Calcar & van Emmerik 2019 (10 Asian/European rivers, items), van der Wal et al. 2015 (Danube, Rhine,
Po, nets), van Emmerik et al. 2023 (Meuse, including the July 2021 flood), Pessenlehner et al. 2024 (Danube, Austria),
Pogojeva et al. 2023 (Black Sea rivers), Pinto et al. 2024 (Odaw), Requiron & Bacosa 2022 (Pulauan), Jia et al. 2025
(Saigon, camera counts), Meijer et al. 2020 Motagua (figshare; the source of the Meijer 2021 S3 Motagua value),
Pinheiro et al. 2025 (Portoviejo, EIDC; first South American river), MRC 2022 (Can Tho; excluded from the model test,
inside the Mekong delta), Eco 2024 (Feza River trap; excluded, below HydroRIVERS resolution).

**Conversions (new folder `conversion/`).** Item counts and short campaigns are converted to annual plastic mass with
three pre-registered rules fitted on ground truth only (no model value was used):
- Annualisation (Workstream C): blind validation on long records. Item rows use C3 (naive x 365.25, shifted by the
  campaign-design bias; no seasonal factor), a declared deviation from the frozen C1 justified by the blind score.
  Mass snapshot rows keep C1 with the annualisation uncertainty sigma_A added.
- Item mass (Workstream B, rule v2): 17.1 g per visible plastic item (sigma 0.567 dex, 5-95 % 2.0-146 g; 21 paired
  count-and-weight studies), plastic item share P = 0.86 for all-litter counts unless reported.
- Visibility (Workstream E, rule E0_mass_v2): surface-visual and camera fluxes x 1.33 (5-95 % 1.0-1.6) for the
  submerged load, from paired surface/depth sampling.
`item_rows_harmonised.csv` gives the 44 item rows in plastic t/yr with their combined uncertainty.

**Corrections and changes in existing tables.**
- `observations_qc.csv`: visibility columns `visibility_rule`, `plastic_t_yr_ann_vis(_lo/_hi)` (E0_mass_v2). The primary
  analysis of the accompanying paper uses these columns.
- Matching (`site_match_overrides.csv`): 20 new decisions (Workstream A coordinate review).
- Extraction audit extended to all new rows; no unresolved value.
- README: method-gap wording updated to the paired contrast (4-40x on the same river).

## v3.0.0 (2026-12-08)

First release: 166 observations, 22 sources, 76 rivers, 30 countries. DOI 10.5281/zenodo.24983625.
