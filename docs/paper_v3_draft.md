# Measured river macroplastic fluxes: a harmonised, audited database and what it shows about global emission models

*Working draft, methods and results, 2026-12-19 (§4.8, figures and Pacific share updated the same day). Database state: `observations_qc.csv` after the additions of 2026-12-28/30 (Hagenbeek et al. 2026, ISPRA 2024 and addendum R6; 239
observations; primary model test 66 analysis units). Primary unit definition: visibility rule E0_mass_v2, item
rows annualised with C3. Every number below is taken from a committed output file, named in brackets; re-check
them after any data update (the Zenodo release v3.1.0 has the previous 219-observation state). Introduction and discussion are skeletons; see
`docs/v3_paper_outline.md` for the full outline and target journal (ESSD).*

---

## Abstract (draft)

Global models of river plastic emission, such as Meijer et al. (2021), are used to rank rivers and to target
clean-up and interception. Their calibration rests on few measurements: of the 64 calibration values in Meijer
et al. (2021), 39 are model estimates and 25 are measurements from 12 countries. We compiled an open,
harmonised and audited database of measured river macroplastic fluxes: 239 observations from 39 sources, 104
rivers and 36 countries. Every value is traced to a page or table of its source, tagged by measurement method,
converted to plastic mass per year in code, and matched to the river network and to the model outlets. Item
counts were converted to mass, annual flux and visible-to-total flux with three pre-registered, model-blind
rules. We then tested Meijer et al. (2021) and Lebreton et al. (2017) on 66 independent analysis units. Pooled,
observed flux scales with Meijer's prediction with a slope close to one (0.99, 95 % CI 0.85–1.15), but observed
values sit about three times below the model. Adding 32 units converted from item counts gives a statistically
indistinguishable slope (0.96 [0.86–1.08] with 98 units, against 1.03 [0.89–1.19] for the same 66 units in the same unit table); we
report them as a sensitivity because the shift (−0.07) exceeds our pre-set limit of 0.05. This pooled agreement hides two effects. First, measurement method
changes the measured flux by a factor of 4–40 on the same river: relative to the model, surface visual counts sit
about 0.8 dex (×6) below other methods, and only about 0.1 dex of this gap is explained by submerged plastic.
Second, within comparable data (Europe, surface counts) the slope is 0.70–0.74, the level expected if the model
carries about ×3 of independent error per river. Lebreton et al. (2017) shows a stronger compression (slope 0.56).
The Pacific basin, which carries more than half of modelled emission, has only 15 measured units and an
undetermined slope. We conclude that model validation needs explicit method terms, that per-river model values
carry factor-3 or larger uncertainty, and that the largest gap in the evidence is weighed, full-cross-section
measurements on large tropical rivers.

---

## 1. Introduction (skeleton)

- Why per-river estimates matter: river rankings steer interception and clean-up (Meijer et al. 2021; The Ocean
  Cleanup interceptor programme).
- How the models are validated today. Meijer et al. (2021) calibrate on 64 values, of which 39 (Japan) are
  model estimates (microplastic surveys × a literature macro/micro ratio × modelled discharge; Nihei et al.
  2020). Only 25 are measurements, all large rivers measured at the surface only.
- Measurement methods differ: visual counts from bridges, cameras, surface and full-width nets, booms and traps,
  multi-depth sampling. They differ in depth and width covered, size cut-off and whether mass is weighed or
  converted from counts. No open compilation records these differences per observation.
- Closest related work: Stibora et al. (2026, ES&T; code and inputs at 10.5281/zenodo.24723905) harmonise micro-
  and macroplastic transport for ~37 European rivers into kg/yr ranges. Our contrast: global coverage, one row
  per observation with provenance and audit, method classes and quality tiers, matching to model outlets, and
  conversion rules estimated from paired data under pre-registration rather than fixed bounds.
- Aims: (1) build an open, harmonised, auditable database of measured fluxes; (2) use it to test two global
  models while accounting for method.

---

## 2. Data and methods

### 2.1 Literature search and screening

We searched for studies reporting a river macroplastic flux (mass or items per unit time at a known site),
published 2014–2026, with any method. Sources were Google Scholar and OpenAlex queries, citation chains of Meijer
et al. (2021) and of review papers, the EU RIMMEL / JRC programme (González-Fernández et al. 2021), trash wheels and
traps, The Ocean Cleanup publications, grey literature, and repository searches (Zenodo, 4TU, figshare, DANS,
Dataverse, NERC EIDC, via the DataCite API). Search terms and repositories are listed in
`docs/literature_search_guide.md`; the screening log is `data/reference/v3/lit_candidates.csv`, one row per
study × river with status (extracted, rejected with reason, data request).

Inclusion: a measured flux at an identifiable site. Model-only estimates (e.g. Nihei et al. 2020) are excluded
from the test or tagged `model_estimate`. Open datasets included: Clean Currents Coalition (Zenodo), Baltimore
Trash Wheels (official logs), RIMMEL session data (González-Fernández et al. 2021, Supplementary Data 2), Motagua
(figshare 10.6084/m9.figshare.13370954), Portoviejo (NERC EIDC).

### 2.2 Extraction

Each observation records the value as printed, its bounds, unit, period, number of sampling days, method class,
depth and width covered, size cut-off, material (plastic or all litter), mass estimator (weighed, converted from
counts), whether the device is a lower bound (capture devices, partial-width nets), the paired-method group, the
source DOI and page or table (`data/reference/v3/extractions.csv`). Unit conversion and the plastic share of
all-litter values are applied in code (`scripts/v3_build_observations.py`), never by hand. Method classes:
`surface_visual`, `camera`, `surface_net`, `full_width_net`, `multi_depth`, `collection_surface` (booms, traps,
barriers, trash wheels), and `unknown`.

### 2.3 Audit

Every reported number was re-located in the source text (`scripts/v3_audit_extractions.py`,
`audit_extractions.csv`). No value is unresolved. One earlier error was found and corrected (an abstract
subtotal used in place of the total, Cordova et al. 2021).

### 2.4 Network matching

Each site is snapped to HydroRIVERS (largest reach within 5 km; manual overrides documented in
`workstreamA_overrides_round2.csv`), routed to its outlet, and assigned the Meijer et al. (2021) outfalls on the
outlet reach. Observations that cover several outlets (e.g. Jakarta canals) take sub-site coordinates from
`multi_sites.csv` and are compared with the sum of the model over the union of their outfalls. Sites upstream of
the mouth keep their upstream area fraction and distance to the mouth as covariates. Exclusions by design:
sites inside multi-mouth deltas (Mekong, where HydroRIVERS routes the whole river down one distributary; see §4.6 for a sensitivity) and
channels below HydroRIVERS resolution. We do not use MERIT Hydro upstream area at the outfalls; it disagrees with
HydroRIVERS (snapped ρ = 0.36).

Lebreton et al. (2017) mouths (figshare 10.6084/m9.figshare.4725541) are matched to the same HydroRIVERS outlets by
distance and catchment-area agreement (area ratio median 1.00, all within ×2) and summed over the same outlet
reaches as each unit's Meijer value.

### 2.5 Harmonisation to plastic mass per year

Weighed values are converted to plastic t/yr with the reported plastic share where the source gives one. Values
that are counts need three further steps: annualisation (C), item mass (B) and visibility (E). Each step was
designed as a separate workstream with a pre-registration frozen before any model value was read (§2.6). The
full chain for an item-count row is

  plastic t/yr = items_yr (C) × P_plastic × m_item (B) × 10⁻⁶ × R_mass (E),

  σ_total = √(σ_C² + σ_B² + σ_P² + σ_E² + σ_obs²).

Mass snapshots and partial-year rows go through C only; surface-visual and camera mass rows go through E.

### 2.6 Pre-registered conversion rules

All three rules were fitted on ground truth only (long records, paired count–weight studies, paired
surface–depth sampling). No Meijer or Lebreton value was seen while collecting, fitting or selecting them.
Pre-registrations, frozen hashes and changelogs are in `docs/v3_conversion/`.

**Annualisation (Workstream C; `C_preregistration.md`, `C_final_report.md`).** We simulated campaigns of
different design (1, 3, 7, 14 days; one month; two months; three or more months) on long observational records:
daily camera series (Ozama 3 yr, Umgeni 2 yr), 14-day trap samples on the Rhine (KRAKE), three Baltimore Trash
Wheels, and eight Clean Currents rivers with monthly data. Candidate rules were validated leave-one-river-group-out
(12 groups). Main findings: short campaigns land low because flux is event-driven and right-skewed (1–3 day
campaigns underestimate the annual mean by a median factor of about 2, −0.3 dex); a seasonal factor from ERA5-Land
basin runoff does not help (the fitted exponent was k ≈ 0.05 in every held-out fold); and a single day fixes the
annual flux only to an order of magnitude (5–95 % error range 2.2 dex).

| campaign design | median bias (dex) | median abs. error (dex) | σ_A (dex) |
|---|---|---|---|
| 1 day | −0.33 | 0.48 | 0.67 |
| 7 days | −0.17 | 0.32 | 0.51 |
| 1 month | +0.08 | 0.45 | 0.68 |
| 2 months | +0.01 | 0.28 | 0.44 |
| ≥ 3 months | −0.03 | 0.18 | 0.33 |

The frozen parsimony rule selected C1 (ERA5 factor, k = 1) by 0.003 dex over C0. For item rows we adopted C3
(naive annualisation shifted by the design bias, no seasonal factor), which had the best held-out score (0.375 vs
0.392 dex). This is a declared deviation from the pre-registration, justified by the blind validation alone; mass
snapshot rows keep C1. The annualisation uncertainty σ_A is added in quadrature to each row (median σ_obs of
snapshot rows 0.24 → 0.50 dex). Daytime-only methods carry an extra σ_D = 0.15 dex because no published
day:night flux ratio exists. Tidal sites are flagged, not corrected.

**Item mass (Workstream B; `B_preregistration.md`, `B_final_rule.md`).** Four blind agents compiled paired
count-and-weight data for macroplastic (≥ 0.5 cm) in surface river water. After pre-stated quality criteria, the
primary set holds 50 rows from 21 studies (8 in high-income countries). Three model families were compared
leave-one-study-out: a global mean (B1), a regression on gear cut-off and income (B2), and category-specific masses
(B3). B1 was selected (LOSO median absolute error 0.49 dex, i.e. a typical error of ×3; 90 % interval coverage
86 %). **Rule v2: m_item = 17.1 g per visible plastic item (σ = 0.567 dex; 5–95 % 2.0–146 g).** For all-litter
counts the plastic item share P is the reported one, else the pooled 0.86 (5–95 % 0.41–0.98). Item mass is the
largest single uncertainty in the conversion. Sensitivities: B2 (10.8 g for high-income countries), without the
three Jakarta net studies (9.4 g). A follow-up test (Workstream S, pre-registered) found no dependence of item mass
on river discharge (γ = −0.02 ± 0.10 dex per decade of Q, 90 % CI −0.18 to +0.14), so B1 stays constant.

**Visibility (Workstream E; `E_preregistration.md`, `E_final_report.md`).** Surface visual counts and cameras see
only floating, visible plastic. From paired surface and depth-resolved sampling (5 studies, 38 rows,
`surface_depth_pairs.csv`) the hidden share is large in items (R_items ≈ 3–25) but small in mass, because
submerged items are light: R_mass = 1.57 (Waal), 1.50 (IJssel), 1.004 (Mekong). With fewer than four pair rivers
in mass, the frozen selection rule gives a constant: **E0_mass_v2, R_mass = 1.33 (5–95 % 1.0–1.6)**, applied to
surface-visual and camera fluxes before unit aggregation. Nets, traps and devices are unchanged.

### 2.7 Quality tiers, precision and analysis units

Tiers: A, full-year measured mass; B, at least three months or seasonal coverage; C, snapshot or items only.
Per-observation precision σ_obs comes from reported bounds, else interannual standard deviation, else the tier
median, plus the conversion uncertainties above. Variants (alternative extrapolations of the same data) and
upstream sites are kept in the database but not in the primary test. Observations overlapping Meijer's own
calibration data are flagged (`meijer_overlap`). The analysis unit is one campaign × outfall set; a unit's value
is the median of its observations in log space.

### 2.8 Statistical model

For each unit i,

  log10 F_obs,i = a + b · log10 E_i + ε_i,  ε_i ~ N(0, s² + σ_obs,i²),

where E_i is the model prediction summed over the unit's outfalls. Capture devices and partial-width nets are
lower bounds and enter a Tobit likelihood as left-censored values. Confidence intervals come from a bootstrap over
units (500 draws). We report the slope b, the offset at fixed slope 1, the residual scatter s and Spearman's ρ.
Method and region effects enter as offsets, either with a common free slope or at slope 1. Sensitivity runs: drop
lower bounds, tiers A/AB only, drop units overlapping Meijer's calibration data, leave-one-campaign-out.

A slope below one has two readings. Model-free: the model's between-river contrasts exceed the observed ones. As
measurement error: if the model is unbiased but carries independent noise σ_u per river, the expected slope is
λ = 1 − σ_u² / var(log10 E). We report the σ_u implied by each slope; this reading assumes the error is
independent of the true flux.

Ocean basin is assigned from the outlet location (`scripts/v3_ocean.py`; South China, Java, Celebes, Sulu and Banda
seas to the Pacific; Malacca Strait and Arafura/Timor to the Indian Ocean).

---

## 3. Data records

| | count |
|---|---|
| observations | 239 (188 primary, 33 upstream sites, 18 variants) |
| sources | 39 |
| rivers / countries | 104 / 36 |
| method class | surface visual 135, collection devices 69, multi-depth 14, surface net 10, full-width net 6, camera 3, unknown 2 |
| mass basis | weighed 95, converted from counts 60, items only 84 |
| tier | A 71, B 54, C 114 |
| primary model test | 89 observations → **66 units**, 57 rivers, 26 countries, 18 sources, 12 censored |
| item-derived sensitivity | + 60 item rows → 32 units (4 lower bounds), 98 units in total |
| delta sensitivity | + 3 delta units (Mekong, Red River, Po; all lower bounds), 101 units in total |

*Table 1 (to format).* Figure 1: map of observations by method (`results/figures/v3/fig1_observation_map.png`).
The interactive map is published separately. Release: Zenodo 10.5281/zenodo.25418308 (v3.1.0, 219 observations, before the
Hagenbeek et al. 2026, ISPRA 2024 and R6 rows; CC BY 4.0; first release v3.0.0, 10.5281/zenodo.24983625).

---

## 4. Results

### 4.1 Pooled comparison with Meijer et al. (2021)

On the 66 primary units, observed flux scales with the model with a slope of **0.99 [0.85, 1.15]** (Tobit, 12
censored; intercept −0.49, scatter 0.76 dex). At slope 1 the offset is **−0.51 dex**: observed fluxes sit about
×3.2 below the model; the median ratio is 0.17. Spearman ρ = 0.77. Figure 2 (`results/figures/v3_paper/fig2_observed_vs_meijer.png`).
[`revalidation_summary_vis_E0_mass_v2.csv`]

| subset | n (censored) | slope [95 % CI] | offset at slope 1 (dex) |
|---|---|---|---|
| all units | 66 (12) | 0.99 [0.85, 1.15] | −0.51 |
| without lower bounds | 54 (0) | 0.95 [0.78, 1.11] | −0.65 |
| tiers A + B | 60 (11) | 1.02 [0.85, 1.21] | −0.58 |
| no overlap with Meijer's calibration data | 50 (12) | 0.95 [0.79, 1.20] | −0.49 |
| Meijer ≥ 10 t/yr | 42 (12) | 1.09 [0.76, 1.40] | −0.49 |
| surface visual only | 35 (0) | 0.74 [0.26, 0.99] | −0.91 |
| all other methods | 31 (12) | 0.81 [0.40, 1.18] | −0.12 |

Leave-one-campaign-out slopes stay within 0.96–1.02, with one exception: dropping the RIMMEL visual programme
(28 units) gives 0.77 and moves the offset to −0.19 dex [`revalidation_loco_vis_E0_mass_v2.csv`]. Raw Meijer
values are within ×10 of the measurement for 58 % of units and within ×3 for 26 %; the median absolute error is
0.90 dex [`results/v3_visibility_comparison.md`].

### 4.2 Same river, different methods

Independently of any model, rivers measured with more than one method show large method gaps. Visual counts sit
below nets and traps by −1.12 dex on the Saigon, −1.62 dex on the lower Danube and −0.65 dex on the Rhine (sites
within 500 km of the mouth; mean −1.13 dex), i.e. a factor of 4 to 40 [`redteam_paired_vis_E0_mass_v2.csv`].
Figure 3 (`v3_paper/fig3_same_river_methods.png`). On the Danube the spread is itself large: a multi-depth estimate at
Isaccea (9.5 t/yr) and a surface-net estimate at Galați (570 t/yr) differ by ×60.

### 4.3 Method and region offsets

With a common slope and an offset per method (slope 0.72 [0.43, 0.91]), or at slope 1, surface visual counts sit
lowest [`revalidation_methods_vis_E0_mass_v2.csv`]:

| method (units) | offset at slope 1 (dex) [95 % CI] |
|---|---|
| surface visual (35) | −0.91 [−1.21, −0.62] |
| camera (3) | −1.13 [−1.50, −0.63] |
| multi-depth (5) | −0.55 [−1.17, −0.04] |
| full-width net (6) | −0.23 [−0.66, 0.36] |
| surface net (4) | +0.52 [0.01, 1.11] |
| collection devices (11; 10 lower bounds) | +0.72 [−0.18, 4.0] |

Method and region are confounded: almost all visual units are European (RIMMEL). Fitted jointly at slope 1,
surface counting is −0.81 dex [−1.30, −0.37] below other methods, capture methods outside Europe sit at the model's
level (+0.10 [−0.31, 0.66]), and a Europe offset is not established (−0.26 [−0.79, 0.24])
[`redteam_method_by_region_vis_E0_mass_v2.csv`]. Figure 5 (`v3_paper/fig5_method_region_offsets.png`). As covariates in the
free-slope model, converted (vs weighed) mass, full-year coverage (+0.73 [0.13, 1.33]) and distance to the mouth
(+0.45 per 100 km [0.21, 1.51]) all matter; size cut-off does not (−0.02 per cm, n = 23)
[`redteam_covariates_vis_E0_mass_v2.csv`].

**How much of the visual gap is submerged plastic?** Applying E0_mass_v2 moves the visual offset by exactly
log10 1.33 = 0.12 dex (joint model: −1.22 → −1.09 dex); within-campaign ranks cannot change under a constant
factor. The submerged load explains about 10 % of the visual gap in mass. The rest must come from the item mass of
surfaced items, time and width coverage, or selection (the RIMMEL rivers are small and European)
[`results/v3_visibility_comparison.md`].

### 4.4 Slopes within comparable data

The pooled slope near one arises from joining groups with different method offsets. Within groups that share a
method or a region, slopes are below one [`redteam_within_groups_vis_E0_mass_v2.csv`]:

| group | n (censored) | slope [95 % CI] | implied σ_u (dex) |
|---|---|---|---|
| Europe | 43 (1) | 0.70 [0.41, 1.06] | 0.45 |
| surface visual | 35 (0) | 0.74 [0.29, 0.98] | 0.53 |
| outside Europe (nets, booms, devices) | 23 (11) | 0.04 [−0.41, 0.91] | 0.66 |
| Meijer's own measured calibration data (V2 S3, 64) | 64 (0) | 0.64 [0.49, 0.80] | 0.57 |
| V2 S3 + V3, source offsets | 114 (12) | 0.77 [0.66, 0.90] | – |

The within-group slopes match the attenuation expected if Meijer's per-river values carry 0.45–0.65 dex (×3–4.5)
of independent error. Counterfactual: adding the paired visual contrast (1.13 dex) back to the visual units gives a
pooled slope of 0.74 and an offset of +0.06 dex [`redteam_counterfactual_vis_E0_mass_v2.csv`]. Figure 4
(`v3_paper/fig4_slopes_vs_attenuation.png`).

### 4.5 Second model: Lebreton et al. (2017)

On 65 units (the Douro has a Lebreton value of exactly zero), Lebreton et al. (2017) compresses more than Meijer
et al. (2021) in every group [`othermodels_summary_vis_E0_mass_v2.csv`]:

| group | Meijer 2021 | Lebreton 2017 |
|---|---|---|
| all units (65) | 0.99 [0.83, 1.13] | 0.56 [0.42, 0.68] |
| Europe (42) | 0.71 [0.47, 1.11] | 0.44 [0.30, 0.57] |
| surface counting (37) | 0.78 [0.56, 0.99] | 0.52 [0.31, 0.67] |

Read as noise, Lebreton's per-river error is 1.2–1.3 dex. The two models agree only moderately with each other
(r = 0.71; SD of log ratio 1.39 dex; median Lebreton/Meijer 0.18). Figure 6 (`v3_paper/fig6_lebreton_vs_meijer.png`).

### 4.6 Item-count rivers (sensitivity)

The 60 item-count rows, converted with C3, B1 and E0_mass_v2 (visual rows only), add 32 units, mostly tropical Asian and Italian rivers.
They sit at the level of weighed data relative to Meijer (class offset vs weighed +0.03 ± 0.22 dex with C3; −0.26 ± 0.28
with C1 before the Hagenbeek et al. 2026 unit), so item mass resolves most of the old gap between converted and weighed values. They do not degrade rank
agreement (Spearman over all units 0.773 → 0.807 with C3). With these units the pooled slope is **0.96 [0.86, 1.08]**
(98 units, 16 censored), against 1.03 [0.89, 1.19] for the same 66-unit baseline built the same way
[`results/v3_U3_tobit_C3.md`]. *(Note: the U3 unit table aggregates slightly differently from §4.1, hence 1.03
here vs 0.99 there; the shift with items is what matters.)*

In the first 85 units, the item units fell further below the fit the larger the river (excess trend −0.11 dex per decade of
modelled flux with C3). Two pre-registered follow-ups tested the obvious explanations. Item mass does not grow with river
size (Workstream S). Width extrapolation and campaign length explain about half of the trend in the first 85 units (Workstream W;
`W_final_report.md`). On those 85 units
both frozen promotion thresholds were missed by about 0.01 dex (slope shift −0.060 vs 0.05; excess trend −0.107 vs
0.10). Adding one unit found later (Hagenbeek et al. 2026, Chao Phraya, 4,390 t/yr, 5–95 % 275–70,100) meets the trend
threshold (−0.073) but not the shift (−0.053), and that addition was not blind; its choices follow existing rules, and correcting it for tides or removing
rubber items leaves the slope at 0.97 (`R4_hagenbeek2026_addendum.md`).
Ten Italian rivers with a full year of visual counts (ISPRA 2024; 0.1–12 t/yr) were then added under the same rules, with the
Tiber (minor distributary) and the Po (delta) left out. With these 96 units the trend disappears (+0.04) and the slope is 0.98 [0.86, 1.09], a shift of −0.0502 that
misses the 0.05 limit by 0.0002. Including the Po,
correcting two tidal sites or using a lighter item mass moves the slope between 0.97 and 1.00 (`R5_ispra2024_addendum.md`).
A last batch, with its rules committed before the fit (`R6_new_rivers_deltas_addendum.md`), added the Tiber (both mouths, 18.8 t/yr), the
Aarhus River (a boom, lower bound) and a full year of counts for the Odaw, which replaces a December-only value and lowers it from 407 to
98 t/yr. The trend stays absent (+0.02), but the slope falls to 0.96 and the shift grows to −0.071. The two fits are statistically
indistinguishable (0.96 [0.86, 1.08] and 1.03 [0.89, 1.19]) and support the same conclusion, but the limit was set in advance and is not
met, so **the 66-unit fit stays primary and the 98-unit fit is the main sensitivity.** The thresholds were not relaxed after seeing
the result.

**Delta basins.** Sites above or inside a multi-mouth delta cannot be matched to one outlet. As a further sensitivity we compared three of
them with the sum of all Meijer outlets of the delta, treating the measurement as a lower bound because it misses the plastic that enters
downstream. The measured flux is 73 % of the model sum in the Mekong (1,385 of 1,898 t/yr), 94 % in the Po (6.3 of 6.7 t/yr) and 2 % in
the Red River (89 of 4,701 t/yr). With them the slope is 0.97 [0.86, 1.09] (101 units, 19 censored), and between 0.95 and 0.97 over the
six pre-set variants [`results/v3_R6_deltas.md`]. The Red River and Po units are not independent of older weighed units on outlets of the same deltas,
and 96 % of the Mekong value comes from one wet-season net campaign.

Same-outfall pairs of item-derived and weighed values (no model involved) differ by a median of −0.06 dex with
C3 (−0.46 with C1), but there are only four (Saigon −0.50, Rhine +0.39, Ciliwung +1.72, Citarum −2.02).

### 4.7 By ocean basin

| basin | without items: n (censored), slope | with items: n (censored), slope |
|---|---|---|
| Atlantic | 48 (3), 0.86 [0.62, 1.17] | 68 (7), 0.82 [0.66, 1.02] |
| Pacific | 15 (7), 0.34 [−0.36, 1.28] | 25 (7), 0.59 [0.02, 1.53] |

[`results/v3_U3_tobit_C3.md`]. Pacific-draining rivers carry more than half of Meijer's modelled emission (56 % of the 31,819 outlets' emission
with `scripts/v3_ocean.py`, from 52 % of outlets), but only 15 measured units, 7 of them lower bounds. The Pacific slope is undetermined even with
the item units, and with the Mekong and Red River deltas (0.60 [0.17, 1.44], 27 units). Appendix A asks whether satellite remote sensing can fill this gap; it cannot at present.

### 4.8 Within-campaign ranks, transferable accuracy and retention

- **Rank tests within campaigns** (`v3_rank_tests.py`; `ranktest_pooled_vis_E0_mass_v2.csv`; fig 7). Within one
  campaign the method offset cancels, and a constant visibility factor cannot change ranks. Across the six mass
  campaigns (50 outfalls, 425 pairs) pair concordance is 0.58 [0.45, 0.70] for Meijer, 0.62 for Lebreton, 0.65 for
  basin area and 0.68 for discharge (Meijer − discharge −0.10 [−0.23, 0.02]). RIMMEL supplies most pairs, and within
  its 28 rivers Meijer has no ranking skill (ρ = 0.19; 0.05 on per-track counts). Without RIMMEL (5 campaigns, 32
  outfalls, 172 pairs) Meijer reaches 0.72 [0.60, 0.83] and beats basin area by +0.37 [0.18, 0.57] and discharge by
  +0.34 [0.14, 0.54]. Meijer's ranking skill comes from contrasts between regions (driven by the waste data), not
  from ordering rivers within a region.
- **Accuracy that transfers** (`v3_accuracy.py`; `accuracy_metrics_vis_E0_mass_v2.csv`; 65 units, the Douro has
  no Lebreton value). As published, Meijer is within ×10 for 58 % [46, 71] of units and within ×3 for 26 %.
  Recalibrated leave-one-river-out it reaches 80 % within ×10, but that flatters it: the fit learns each campaign's
  level from its sister units. Held out by source, a free-slope recalibration falls to 54 % [42, 66] (48 % with a
  method offset), no better than the raw model. What transfers is a level correction with Meijer's slope kept at
  1 plus a method offset (counts converted to mass vs weighed): **75 % [65, 86] within ×10 and 43 % within ×3**,
  mean error +0.10 dex. It holds for uncensored units (81 %) and in Europe (81 %), less so outside Europe (65 %
  [43, 83], 23 units). Lebreton, basin area and a constant, each with a method offset, reach 29–32 %. The slope
  below one describes these data; it is not a correction to apply to new rivers.
- **Along-river retention** (`v3_along_river.py`; `alongriver_fit.csv`; fig 8). Retention is tested on down/up
  flux ratios within one campaign, so the visibility factor cancels and the result is unchanged. On 23 consecutive
  same-campaign site pairs, Meijer's ~100 km e-folding retention and no retention fit equally well (RMS 0.33 vs
  0.35 dex without the July 2021 Meuse flood; best e-fold 176 km [10, 979]). The data cannot test the
  river-transport term. The flood pair itself drops by −1.58 dex over 156 km, consistent with floodplain deposition.

---

## 5. Discussion (skeleton)

- **Pooled agreement is partly an artefact.** A slope of one arises from joining a low visual-count cluster
  (mostly small European rivers) with capture methods elsewhere. Within comparable data the model spreads rivers
  further apart than observations do.
- **Consequence for rankings: winner's curse at the top.** Shrinkage toward the mean is the right way to read a
  single ranking, but the fitted slope does not transfer to unseen campaigns. What transfers is a level correction
  with a method term.
- **The level offset mixes model and measurement.** "Meijer is ×3 too high" is relative to what each method
  measures: surface only, > 0.5 cm, items converted to mass. The method gap (×4–40 on the same river) is as large
  as the model offset.
- **Why visual counts read low.** Submerged plastic explains about 0.1 dex in mass. Item mass of surfaced items,
  campaign length (short campaigns read ×2 low) and width coverage remain.
- **Recommendations for measurement:** report method, depth and width covered, size cut-off and mass estimator;
  validate models with method terms; publish device catch logs, since operators hold most weighed tropical data.
- **What would settle it:** simultaneous visual counts and depth-integrated, weighed sampling on a large, turbulent
  tropical river, and catch records from interceptors and barriers in the Pacific basin.

## 6. Limitations

- 66 units; weighed tropical fluxes are few; capture devices are lower bounds (12 censored units).
- Method and region are confounded (most visual units come from one European programme); the Europe offset is not
  established.
- One source (RIMMEL/Stibora) supplies 28 of 66 units; its removal changes the pooled slope from 0.99 to 0.77.
- Item-derived values carry about 0.8 dex of uncertainty each; item mass (σ 0.57 dex) dominates.
- The Hagenbeek et al. 2026, ISPRA 2024 and R6 units were added after the first results were known. Their choices follow existing
  rules and were written down before each fit, but they were not (or only partly) blind.
- C3 for item rows is a declared deviation from the frozen annualisation rule.
- Two models only (Mai et al. 2020 per-basin values are not public).
- The noise reading of slope < 1 assumes model errors independent of the true flux.

## 7. Data and code availability

Database: Zenodo 10.5281/zenodo.25418308 (v3.1.0, CC BY 4.0; first release v3.0.0, 10.5281/zenodo.24983625). Code:
github.com/pablocs116/river-plastic-ranking (`scripts/v3_*.py`, `notebooks/12_v3_revalidation.ipynb`;
pre-registrations in `docs/v3_conversion/`). Third-party inputs: HydroRIVERS, ERA5-Land, Meijer et al. 2021
(figshare 14515590), Lebreton et al. 2017 (figshare 4725541).

---

## Appendix A. Can satellite remote sensing fill the Pacific measurement gap?

*Figures: A1 = `phase1/results/fig2_detectability_curves.png`, A2 = `phase1/results/fig3_limit_vs_residual.png`
(updated 2026-12-30 with the residuals measured in real EnMAP scenes and the real-background f₈₀),
A3 = `sentinel2_pasig/pasig_maps_turbcorr.png` (optional panel `pasig_examples.png`), A4 (optional) =
`phase1b_real_enmap/motagua/Motagua_2024-02-10_EnMAP_LAND_FDI_MF_vs_S2.png`. Code and data: `satellite/phase1/`,
`satellite/phase1b_real_enmap/`, `satellite/phase1c_devries/` and `satellite/sentinel2_pasig/` (project library, not
in this repository).*

### A.1 Motivation

Pacific-draining rivers carry more than half of the modelled emission in Meijer et al. (2021): 56 % in our basin
assignment (`scripts/v3_ocean.py`), from 52 % of outlets. Yet only 15 of our measured units are in this basin, and the Pacific-only
calibration slope is undetermined (Section 4.7). We therefore asked whether spaceborne optical sensors could
provide independent, spatially extensive observations of floating plastic at Pacific river mouths. We used three
tests: a sensor-level detectability study for the EnMAP hyperspectral imager (30 m, 224 bands, 420–2450 nm), a
multi-year Sentinel-2 pilot at the largest modelled emitter, the Pasig River (Manila), and a check of the simulated
detection limit against real EnMAP scenes over five river mouths and coastal waters (A.5).

### A.2 EnMAP detectability from a laboratory library

**Data.** We used the hyperspectral reflectance library of Olyaei et al. (2024): 2,078 spectra, 350–2500 nm, of
seven debris types (PET, HDPE, LDPE, PP, EPS foam, mixed and weathered plastics) at measured cover fractions of
0.5–82 %, over clear, turbid (58–313 mg L⁻¹) and foamy water.

**Sensor model.** The spectra were convolved with Gaussian spectral response functions centred on the 224 nominal
EnMAP bands. The FWHM was taken as 1.2 × band spacing, an approximation; results did not change for ±20 %. We
retained 193 bands outside the strong water-vapour absorptions. Instrument noise followed the mission SNR
requirements (400 at 495 nm, 170 at 2200 nm, for a 30 % reflectance reference), scaled with √signal, so the
effective SNR over dark water is far lower.

**Simulation.** Pure-plastic signatures implied by spectra with f ≥ 15 % were split into disjoint halves. One half
generated synthetic pixels, x = (1 − f)·water + f·plastic + noise; detectors only saw the other half. Each pixel
also carried a smooth atmospheric-correction/glint residual and a spectrally correlated (30 nm) unmodelled residual
of standard deviation σ_r. About one third of the backgrounds contained 0–50 % foam as a confounder. We compared a
matched filter (MF), SAM, NNLS and FCLS. Thresholds were set at a 5 % false-positive rate on independent
plastic-free pixels. The detection limit f₈₀ is the smallest cover fraction reaching 80 % sensitivity.

**Results** (Fig. A1, A2). Under sensor noise alone, the MF detects 0.1–0.5 % cover. The limit, however, is set by
the unmodelled radiometric residual, not by the instrument. With σ_r = 0.0015 reflectance, close to the residual
later measured over water in real EnMAP scenes (0.0012 in the VNIR, 0.0017 in the SWIR; A.5), the median f₈₀ is 2 % for the MF (1–5 % across polymers,
i.e. 9–45 m² per 900 m² pixel), 5 % for NNLS/FCLS and 10 % for SAM. f₈₀ roughly doubles for every additional 0.001
of residual. Transparent PET, PP and weathered plastics are the hardest to detect; bright EPS foam is the easiest.
On the measured mixtures, reflectance is only weakly linear in cover fraction (median R² ≈ 0.57) because of
item-to-item variability. FCLS retrieves abundance with a mean absolute error of about 3 percentage points at
f < 5 %. Hyperspectral data at 30 m can therefore flag accumulations but cannot quantify them.

**Test on independent spectra.** The split above reuses a single library, so we also applied the same MF, unchanged,
to spectra from a different laboratory (de Vries et al. 2023): 65 non-submerged samples of pristine,
ocean-harvested, medical and biofouled plastics. The criterion, a median f₈₀ no more than twice that of held-out
Olyaei spectra, was fixed before the run. Here f₈₀ is computed for each spectrum separately, foam is among the
backgrounds, which are simulated, and σ_r = 0.0007, the residual first measured over water in the visible and
near-infrared bands (VNIR) of the water-mode EnMAP product (A.5). With VNIR and shortwave-infrared (SWIR) bands, the
median f₈₀ was 1.6 % against 0.9 % for the held-out spectra (ratio 1.8), so the criterion was met narrowly; with
σ_r = 0.0015, close to the SWIR residual later measured in land-mode scenes, it was 3.2 % against 1.6 % (ratio 2.0).
Applying the ratio of 1.8 to the real-background limit of A.5 (1.5 %) places these field plastics at an f₈₀ of about
2.5–3 %; this is an extrapolation, not a rerun on real backgrounds. With VNIR bands only (≤ 860 nm) it was 11 % against 4.5 % (ratio 2.5), and the criterion was not met.
Differences between materials were large: PP was detected below 1 % cover in most cases, whereas most XPS and some
PET samples required more than 10 %. Under 5 mm of water, 85 % of the laboratory samples were undetectable at any
cover with VNIR and SWIR bands. The filter therefore transfers to unseen floating plastics only when SWIR bands are
available, and not to submerged ones.

**Caveats.** The library contains no spectra of aquatic vegetation (e.g. water hyacinth), wood or bank material.
The split is by spectrum rather than by specimen, and the independent samples include several thicknesses of the same
materials. Their empty sample holder reflects 2–5 %, so the values for transparent dry samples are uncertain.
Laboratory and satellite reflectance conventions are assumed equivalent. These choices make the limits above optimistic.

### A.3 What cover fractions do rivers produce?

Cover fraction equals surface density times projected item area. For a river 200 m wide flowing at 0.5 m s⁻¹, with
items of ~0.02 m², visual fluxes of 10³, 10⁴ and 10⁵ items h⁻¹ correspond to 0.006 %, 0.06 % and 0.6 % cover.
Reaching the ~2 % limit requires ~1 item m⁻², or ~3.6 × 10⁵ items h⁻¹. Such densities occur only in transient
accumulations (eddies, fronts, booms, vegetation rafts, flood pulses), not in the mean flux that Meijer et al.
(2021) model.

Pixel size limits coverage further. We estimated channel width from HydroRIVERS mean discharge with W = 7.2 Q^0.50,
the world-rivers regression of Moody & Troutman (2002). It was fitted to widths measured at the discharge of the
survey rather than at a fixed flood discharge, so it suits the water width seen on a typical acquisition date. As
an upper bound we used W = 13.1 Q^0.5 (Hou et al. 2019), a width 1.8 times larger and roughly the bankfull
convention of Andreadis et al. (2013), who apply the 7.2 Q^0.5 relation to the mean annual peak flow. Rivers at
least 90 m wide (≥ 3 pixels) carry only 25–39 % of global and 27–37 % of Pacific modelled emission (203–555 Pacific
rivers). The share is 14 % for Indonesia, 10 % for Malaysia and 0 % for Panama and Guatemala. The top modelled
emitter, the Pasig, is ~97 m wide, at the limit.

### A.4 Sentinel-2 pilot at the Pasig mouth

We computed the Floating Debris Index (FDI; Biermann et al. 2020) from Sentinel-2 L2A for 2019–2026: 1,729
acquisitions, of which 178 dates had at least half of the open water clear. We flagged water pixels at least 30 m
from shore whose FDI exceeded the scene median by more than 5 robust standard deviations. Recurrent anomalies form a
diffuse, fan-shaped pattern that matches the river's sediment plume (Fig. A3). They persist after regressing out
red reflectance, and peak in the dry season (December–February) rather than the wet season. We found no compact
patches or filaments attributable to floating litter in open water on clear days. The 90 m channel itself was too
often misclassified by the scene mask to be analysed. In a turbid urban estuary, FDI anomalies are dominated by
suspended sediment and cannot be attributed to plastic without coincident ground truth.

### A.5 Check against real EnMAP scenes

We tested the simulated detection limit against nine EnMAP L2A scenes over river mouths and coastal water: the Chao
Phraya, the Mekong, the Yangtze, Manila Bay and the Motagua (2022–2026). The water-mode L2A product cannot be used
for this purpose: over water it sets reflectance above ~870 nm to zero and partly clips the 800–870 nm range, which
removes the near-infrared and SWIR bands where floating material stands out. We therefore used the same scenes
processed with land-mode atmospheric correction, which keeps surface reflectance across the full spectrum, also
over water. Over water the land-mode SWIR is not zero (median 0.005–0.006), an atmospheric-correction offset that is
spectrally flat and varies slowly in space, so the matched filter largely absorbs it.

From 400 × 400 px windows of open water we removed the first five principal components of each window. The RMS that
remains is 0.0012 in the VNIR and 0.0017 in the SWIR (window ranges 0.0008–0.0017 and 0.0011–0.0024). That is close
to the "realistic" residual assumed in A.2 (0.0015). Pixel-to-pixel noise is 2–3.3 times the mission-requirement
sensor model. We then implanted library plastic spectra into the real water pixels. A matched filter reaches 80 %
detection at a 5 % false-positive rate at a median cover of **1.5 %** of the pixel (0.5–3 % across windows, about
14 m² per 30 m pixel), with or without implanted foam confusers. In dark, clear water (Manila Bay, Motagua) the limit
falls to 0.5–0.75 %; in the Mekong plume fronts it rises to 2–3 %. With VNIR bands only, the median is 5 %
(0.5–7.5 %). The SWIR bands therefore improve the limit about threefold and make it insensitive to foam. These limits
are optimistic, because the plastic is implanted into already corrected reflectance, without the distortion the
atmospheric correction would add to a real floating patch.

Over the Motagua mouth on 10 February 2024, the linear surface feature seen in a Sentinel-2 image taken 40 minutes
earlier is recovered in EnMAP with an FDI-equivalent index. More than 150 m from the coast, 32 % of the feature's
pixels are anomalous (z > 3) against 0.35 % of other sea pixels, about 90 times more. However, its excess spectrum
is strongest in the visible, with NDVI −0.3 (not vegetation) and a SWIR-to-NIR excess ratio of 0.2–0.3. That lies
between the foam (0.13) and plastic (0.5–1.0) library spectra and shows no clear absorption at 1215 or 1730 nm. We
therefore read it as a convergence line of foam, sediment and mixed floating material, not as confirmed plastic. If
it were plastic, its excess at 865 nm would correspond to at most ~10 % pixel cover.

### A.6 Implications

Optical remote sensing at 10–30 m cannot currently provide emission-scale constraints for the Pacific. The ~1.5 %
detection limit is now confirmed with real EnMAP backgrounds (A.5), so the obstacle is not the sensor: mean river
fluxes produce cover fractions one to two orders of magnitude below it (A.3). EnMAP can resolve the same
accumulation lines as Sentinel-2 and adds a full spectrum, but attributing them to plastic needs field confirmation,
ideally a scene acquired just after a flood. It would at best
record episodic accumulation events in the minority of rivers wide enough to resolve. Any comparison with
Meijer et al. (2021) would therefore be limited to rank correlation of event counts, which has low statistical
power with ~15 rivers and on-demand acquisitions. Very-high-resolution imagery (< 1 m) can resolve individual items
but cannot yet be applied systematically to hundreds of rivers. Closing the Pacific gap therefore depends on in-situ
observations, such as bridge cameras, barrier and interceptor catch records and visual counts. We prioritise these
in our data requests.

---

## References (partial; to complete)

- Andreadis, K. M., Schumann, G. J.-P., Pavelsky, T. (2013) Water Resour. Res. 49, 7164–7168.
- Biermann, L. et al. (2020) Sci. Rep. 10, 5364. doi:10.1038/s41598-020-62298-z
- de Vries, R., Garaba, S. P., Royer, S.-J. (2023) Earth Syst. Sci. Data 15, 5575. doi:10.5194/essd-15-5575-2023
  (data: 10.4121/769cc482-b104-4927-a94b-b16f6618c3b3 and 10.4121/7c53b72a-be97-478b-9288-ff9c850de64b)
- González-Fernández, D. et al. (2021) Nat. Sustain. 4, 474–483. doi:10.1038/s41893-021-00722-6
- Guanter, L. et al. (2015) Remote Sens. 7, 8830–8857.
- Hou, J. et al. (2019) Earth Syst. Sci. Data 11, 1003–1015.
- Lebreton, L. C. M. et al. (2017) Nat. Commun. 8, 15611.
- Meijer, L. J. J. et al. (2021) Sci. Adv. 7, eaaz5803.
- Moody, J. A., Troutman, B. M. (2002) Earth Surf. Process. Landf. 27, 1251–1266.
- Nihei, Y. et al. (2020) (Japanese river macro/microplastic estimates; full reference to add).
- Olyaei, M., Ebtehaj, A., Ellis, C. R. (2024) Sci. Data 11, 1253. doi:10.1038/s41597-024-03974-x
- Stibora, F. et al. (2026) Environ. Sci. Technol.; code and data 10.5281/zenodo.24723905.
- Source studies of the database: see `data/reference/v3/extractions.csv` (`source_doi`).

## Open before sharing outside the project

- [x] §4.8 regenerated on the primary units with E0_mass_v2 (2026-12-19).
- [x] Figures 2–6 redrawn from the `*_vis_E0_mass_v2` outputs: `results/figures/v3_paper/`
  (`scripts/v3_paper_figures.py`). Figures 1, 7 and 8 do not depend on the visibility rule.
- [x] Pacific share of modelled emission checked: 56 % with `scripts/v3_ocean.py` (the appendix draft said 54 %).
- [x] v3.1.0 released on Zenodo (10.5281/zenodo.25418308, 2026-12-19).
- [ ] Introduction and discussion in full; author contributions, funding, competing interests.
