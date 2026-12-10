# Paper outline (V3) — draft 2026-12-08

Replaces the aspirational `docs/paper_outline.md` (ML framing, v1) for the V3 paper. Every number below comes from
`notebooks/12_v3_revalidation_executed.ipynb` or `DEV_NOTES.md`; re-check them after any data update.

## Format and target

- **Type:** data paper with a validation section (database = main contribution; model test = what the data show).
- **Target:** *Earth System Science Data* (ESSD), which publishes data papers of this kind (data in a repository,
  open review, numbers must be reproducible). Fallbacks: *Scientific Data* (stricter data-descriptor template,
  shorter validation section), *Environmental Research Letters* (only for a short results-first version).
- **Length:** ~6,000–8,000 words, 6 figures, 3–4 tables, supplement with the per-observation table.

## Working titles

1. "A harmonised database of measured river plastic fluxes shows that global models overstate differences between rivers"
2. "Measured river macroplastic fluxes (2015–2025): an open, audited database for validating global emission models"

## Key messages (what a reader should remember)

1. An open, audited, model-matched database of measured river plastic fluxes now exists (166 observations,
   22 sources, 76 rivers, 30 countries), every value traceable to a page or table of its source.
2. **Measurement method changes the measured flux by a factor of 4–13 on the same river** (Saigon, Danube,
   Rhine; surface counts below nets and traps), so validating a model without a method term mixes method with model error.
3. **Global models spread rivers further apart than observations do.** Within comparable data, calibration slopes
   are 0.5–0.7 for Meijer et al. (2021) and 0.36–0.56 for Lebreton et al. (2017): the top of current river
   rankings is overstated. Read as noise, ~0.6 dex (×4) per river for Meijer and ~1.2–1.3 dex for Lebreton.
   *The slope describes these data; it does not transfer to unseen campaigns (§4.6). Present it as a diagnosis,
   not as a correction to apply.*
4. **What transfers is a level correction with a method term** (working copy, §4.6). Meijer ÷2.6 for weighed
   catches and ÷11 for counts converted to mass, slope kept at 1. Validated leave-one-source-out: 76% of units
   within 10× and 47% within 3×, against 55% and 24% as published. The free-slope recalibration drops to 44%
   within 10×. Meijer beats basin-area and constant baselines throughout (≤26%).

## Abstract (draft skeleton, ~250 words)

Problem (global river rankings steer clean-up investments; they are validated on few, method-mixed data) ->
what we built (database, harmonisation, audit, matching) -> what the data show (method factor 4–13 on the
same river; slopes < 1 for two models; pooled slope ~1 is an artefact of mixing method groups) -> implication
(validation needs method terms; per-river model values carry factor-4+ uncertainty; top rankings inflated) ->
availability (Zenodo 10.5281/zenodo.24983625, CC BY 4.0; code on GitHub).

## 1. Introduction

- Why per-river emission estimates matter: Meijer et al. 2021 ranking used for targeting (30 Cities, interceptors).
- How they are validated today: Meijer's calibration set (V2 finding: only 25 of 64 values are measurements;
  39 are Japanese model estimates) and scattered case studies; no open compilation of measured fluxes.
- Known methodological heterogeneity (visual counts, nets, booms, cameras; size cut-offs; partial width/depth).
- Closest related work: Stibora et al. 2026 (ES&T; harmonisation code and inputs on Zenodo,
  10.5281/zenodo.24723905). They harmonise micro- and macroplastic transport for ~37 European rivers into
  kg/yr *ranges*, using item-mass bounds (0.53–6.3 g) and a surface-to-full-depth factor. Our contrast:
  - global coverage, not Europe only;
  - one row per observation, with provenance and an audit against the source text;
  - method classes and quality tiers;
  - matching to model outfalls and upstream sites;
  - a method term estimated from the data (converted vs weighed) instead of fixed bounds.
  We reuse their river set via `stibora2026` and cite both the paper and the code deposit.
- Aim: (1) build an open, harmonised, auditable database; (2) use it to test two global models while
  accounting for method.

## 2. Data and methods

2.1 **Literature search and screening** — 2014–2026; 96 screened candidates: 27 extracted, 48 rejected with
    reasons, 13 open, 8 data requests (`lit_candidates.csv`). Inclusion: measured flux at a known site; model-only
    estimates excluded or tagged. Open datasets: Clean Currents Coalition (Zenodo), Baltimore Trash Wheels,
    4TU Red River counts.
2.2 **Extraction** — values as printed, bounds, method, depth/width covered, size cut-off, mass estimator,
    page/table (`extractions.csv`). Unit and plastic-share conversion in code, not by hand.
2.3 **Harmonisation** — to plastic t/yr; all-litter -> plastic with reported shares; items -> mass only where the
    source gives item masses (`mass_basis`: weighed 83, converted 58, items-only 25).
2.4 **Seasonal annualisation** — partial-year values scaled by the basin's ERA5-Land runoff share of the sampled months.
2.5 **Network matching** — HydroRIVERS snap (largest reach within 5 km, overrides documented), route to outlet,
    Meijer outfalls on the outlet reach; multi-outlet observations summed over sub-sites; exclusions (multi-mouth
    deltas above the delta, basins below HydroRIVERS resolution).
2.6 **Quality control** — tiers A/B/C, sigma_obs (reported bounds > interannual SD > tier median), variants and
    upstream sites, overlap with Meijer's own validation data, analysis units (campaign x outfall set).
2.7 **Audit** — every reported number re-located in the source text (113 rows: 0 unresolved; one earlier error
    found and fixed: an abstract subtotal, Cordova 2021) (`audit_extractions.csv`).
2.8 **Statistical model** — log10 obs = a + b log10 E + e, e ~ N(0, s^2 + sigma_obs^2); Tobit likelihood for lower
    bounds (capture devices, partial-width nets); unit bootstrap; attenuation expected from noise
    lambda = 1 − sigma_u^2 / var(log E); method/region offsets at slope 1; leave-one-campaign-out.
2.9 **Second model** — Lebreton et al. 2017 matched to the same outlets (distance + catchment-area agreement).
2.10 **Visibility correction (Workstream E, sensitivity)** — surface visual counts and cameras see only floating,
    visible plastic. A pre-registered analysis (`docs/v3_conversion/E_preregistration.md`, frozen before any model
    value was read) estimates the submerged share from paired surface/depth sampling (5 studies, 38 rows,
    `surface_depth_pairs.csv`; top-layer nets enter as lower bounds). Per the frozen selection rule (< 4 pair rivers
    in mass → constant rule), R_mass = 1.33 (5–95 % 1.0–1.6; rule E0_mass_v2, from Waal 1.57, IJssel 1.50, Mekong
    1.004; v1 = 1.23 also reported) multiplies the surface-visual and camera fluxes before unit aggregation; nets,
    traps and devices are untouched. In items the hidden share is large (R_items 3–25: most items are submerged),
    in mass small, because the submerged items are light (0.1 g vs 7.1 g, Schreyers 2024).

## 3. Data records (the database)

- Files and columns (summary table; full schema in the repository README).
- **Table 1:** observations by method x tier; by region; model-test subset (80 obs, 59 units, 54 rivers, 24 countries, 9 censored).
- **Figure 1:** map by measurement method (`fig1_observation_map.png`).

## 4. Results: what the database shows about global models

4.1 **Pooled comparison** — slope 1.02 [0.87, 1.20], offset at slope 1 −0.70 dex (observed ≈ 0.2 x Meijer),
    scatter 0.74 dex. **Figure 2** (`fig2_observed_vs_meijer.png`). Leave-one-campaign-out slopes 0.89–1.05;
    dropping the European visual programme (28 units) moves the offset to −0.39 dex.
4.2 **Same river, different methods** — Saigon −1.12, Danube −0.73, Rhine −0.62 dex (visual vs net/trap);
    model-independent. **Figure 3** (`fig3_same_river_methods.png`).
4.3 **Method and region** — at slope 1: surface counting −0.74 [−1.15, −0.34]; capture methods outside Europe
    −0.03 [−0.46, 0.43]; Europe −0.39 [−0.82, 0.01] (not established). **Figure 5** (`fig5_method_region_offsets.png`).
    Counterfactual: adding the paired contrast back to visual units gives slope 0.83, offset −0.26.
4.4 **Slopes within comparable data** — Europe 0.59, surface counting 0.71, V2 set 0.64; match the attenuation
    expected from ~0.5–0.65 dex noise. The pooled slope ~1 arises from joining groups with different method
    offsets. **Figure 4** (`fig4_slopes_vs_attenuation.png`).
4.5 **Second model** — Lebreton 2017 on 58 units: slopes 0.56 (all), 0.36 (Europe), 0.49 (surface counting);
    model–model r = 0.71, SD of log ratio 1.39 dex. **Figure 6** (`fig6_lebreton_vs_meijer.png`).

*Sections 4.6–4.8 are working-copy analyses (DEV_NOTES "alternative tests 1–3"); regenerate at v3.1.0.*

4.6 **Accuracy and transferability** (`v3_accuracy.py`, `accuracy_metrics.csv`).
    - Measure: the share of units within 2×/3×/10×.
    - Leave-one-river-out flatters the recalibration (81% within 10×), because it learns each campaign's level.
    - Leave-one-source-out results:
      - free slope: 44%;
      - free slope + method offset: 50%;
      - slope 1 + level: 74%;
      - slope 1 + level + method offset: 76% [66, 85], with mean error −0.08 dex.
    - The free slope is unstable across folds (0.62 with all sources, 0.49 without Stibora).
    - Lebreton, area and constant, each with a method offset: 23–26%.
4.7 **Rank tests within campaigns** (`v3_rank_tests.py`, fig7).
    - Pooled concordance: Meijer 0.59, basin area 0.64, discharge 0.67.
    - Without RIMMEL: Meijer 0.74, better than area by +0.34 [0.09, 0.60].
    - Skill comes from contrasts between regions; within RIMMEL ρ ≈ 0.1.
4.8 **Along-river retention** (`v3_along_river.py`, fig8).
    - 23 consecutive same-campaign site pairs.
    - Meijer's ~100 km e-fold (1%/km) and no retention fit equally well: RMS 0.33 vs 0.35 dex without the Meuse
      flood; best fit 176 km [10, 979].
    - The data cannot test the river-transport term. The 2021 Meuse flood shows strong deposition (−1.6 dex
      over 156 km).
4.9 **Visibility correction** (`v3_visibility_compare.py`, `results/v3_visibility_comparison.md`).
    The visual-count offset is about −1.2 dex; the submerged load explains about 0.1 dex of it in mass.

    | | Meijer uncorrected | Meijer E0_mass_v2 | Lebreton uncorrected | Lebreton E0_mass_v2 |
    |---|---|---|---|---|
    | units (surface counts) | 66 (38) | 66 (38) | 65 (37) | 65 (37) |
    | visual offset, joint (dex) | −1.22 [−1.78, −0.70] | −1.09 [−1.65, −0.58] | −1.28 [−1.98, −0.62] | −1.15 [−1.86, −0.49] |
    | visual offset, slope 1 (dex) | −1.01 [−1.49, −0.63] | −0.89 [−1.37, −0.51] | −0.40 [−1.22, 0.40] | −0.27 [−1.10, 0.52] |
    | pooled slope | 1.02 [0.86, 1.19] | 0.99 [0.84, 1.16] | 0.57 [0.43, 0.70] | 0.56 [0.42, 0.68] |
    | Spearman ρ | 0.772 | 0.772 | 0.732 | 0.731 |

    The correction shifts the offset by log10 1.33 = 0.12 dex (v1: 0.09); within-campaign rank concordance is
    unchanged. The remaining ~1.1 dex must come from item mass of surfaced items, time/width coverage or selection.

## 5. Discussion

- Two readings of slope < 1 and what each assumes: model-free (between-river contrasts overstated) vs
  measurement-error (per-river noise sigma_u; assumes errors independent of the true flux).
- Consequence for rankings: winner's curse at the top. Shrinkage toward the mean is the right *interpretation*
  of a single ranking. As a recalibration for new rivers, though, the fitted slope does not transfer
  (leave-one-source-out). The usable correction is a level plus method offset at slope 1 (§4.6).
- The level offset mixes model overestimation with what the methods miss (surface only, >5 mm, item→mass).
  The ÷4 gap between counted and weighed data says that much of it is measurement, so "Meijer is X× too high"
  is relative to what each method measures.
- Why surface counts read low (only floating, surface layer, visible size; same-river evidence) and what that
  means for Europe's RIMMEL-based picture.
- Recommendations: report method, depth/width covered, size cut-off and mass estimator; validate with method
  terms; publish device catch logs (operators hold most weighed tropical data).

## 6. Limitations (stated up front, not hidden)

- 59 units; weighed tropical fluxes are few; capture devices are lower bounds (9 censored units).
- Method and region are confounded (Europe ≈ one visual programme); Europe offset not established.
- Noise estimate rests on groups being otherwise comparable; intervals are wide (surface counting 0.17–0.93).
- Converted masses (counts x item mass) for most tropical visual data.
- Two models only (Mai et al. 2020 per-basin data not public).
- 14 sources, one of which (Stibora/RIMMEL) supplies 35 of 62 units. The counted-data offset rests on 5 units
  outside RIMMEL. Per-source residuals stay large (van der Wal 2015 −1.2 dex, Clean Currents +0.8).

## 7. Data and code availability

Database: Zenodo 10.5281/zenodo.24983625 (v3.0.0, CC BY 4.0; v3.1.0 when data requests return). Code and notebook:
github.com/pablocs116/river-plastic-ranking (tag v3.0.0; `notebooks/12_v3_revalidation.ipynb`). Third-party
inputs: HydroRIVERS, ERA5-Land, Meijer et al. 2021 (figshare 14515590), Lebreton et al. 2017 (figshare 4725541).

## Open before submission

- [ ] Replies to data requests (R1–R5 sent 2026-12-08; R6 4ocean not sent) -> v3.1.0, rerun notebook 12.
- [x] The 13 remaining to_extract candidates: resolved in round 6 (42 rows, 6 sources incl. van Calcar 2019 from its supplement). See DEV_NOTES.
- [ ] **Restate key message 3 at v3.1.0:** with round 6 the Europe within-group slope is 0.73 [0.43, 1.10] (was 0.59), while the method offset grew to −1.0 dex. The message shifts towards method (key message 2); surface-counting and Lebreton slopes still support it.
- [ ] At v3.1.0: rerun `v3_accuracy.py` (leave-one-source-out), `v3_rank_tests.py` and `v3_along_river.py`. Then
  decide whether 4.6 becomes the main validation result. If so, consider a hierarchical model (source random
  effects + method offsets + censoring) to give the level correction a predictive interval for new rivers.
- [x] Portoviejo, Ecuador (D6): added as `pinheiro2025` (EIDC data; the paper's 6.2 t of plastic is not reproducible from it). Louhajang (D7): no data, rejected.
- [x] Cite and contrast Stibora et al. 2026, "Harmonizing riverine micro- and macroplastic transport measurements"
  (Zenodo 10.5281/zenodo.24723905; same European rivers, kg/yr ranges) in the introduction and discussion.
- [ ] Supplement: per-observation table, matching decisions, screening log, audit table.
- [ ] Author contributions, funding, competing interests; check journal template and figure specs.
- [ ] Optional: contact Meijer / Lebreton before submission (L5 email on hold).
