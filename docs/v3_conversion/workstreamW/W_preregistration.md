---
title: "Workstream W: does step C (width extrapolation + annualisation) flatten the U3 slope? (pre-registration)"
date: 2026-12-12
status: FROZEN 2026-12-12 before any of the quantities below was computed and before any U3/Tobit rerun.
author: Claude (project thread "Revisar extrapolación al ancho en ríos grandes"), for Pablo.
---

# 0. Blinding statement and disclosed prior knowledge

- No Meijer 2021 / Lebreton 2017 / other model value is used to design, compute or select anything in sections 1-4.
  Model values enter only in section 5 (unblinding), after the model-free result of section 3 is written down.
- Disclosed prior knowledge: (i) the motivation is results/v3_U3_tobit_review.md (with the 19 item units the pooled
  slope drops 1.03 -> 0.94; items-only slope 0.46-0.53; item residuals fall ~0.19 dex per decade of Meijer flux
  faster than the other units); (ii) Workstream S ruled out item mass (gamma -0.02 dex/decade) and depth correction;
  (iii) C_final_report.md (C1 frozen; C0 scenario gives the same 0.94 slope; short campaigns ~-0.3 dex low).
- What was inspected before freezing (inputs only, no effect computed): the methods of van Calcar & van Emmerik 2019
  (ERL 14:124051; supplementary xlsx with river width and the binned cross-section distribution per site), Kuizenga
  2023 (Front. Environ. Sci. 11:1180872; Eq. 1 scales each segment count by R/O), van Emmerik 2018 Saigon (Front. Mar.
  Sci. 5:372; 12 points x 15 m track, 60 % of the width observed, counts normalised per metre and integrated),
  Jia 2025 (explicitly scaled), Pogojeva 2023 (70 m track on a 220 m river, already a lower bound in C), and the
  extraction notes of the item rows. Also seen while reading Jia 2025: van Calcar's Saigon value (9266 items/h) lies
  inside the 2018 ebb-tide range at the same bridge (1,409-31,195 items/h).

# 1. Question and hypotheses

Can step C (taking item counts at a bridge to an annual, full-width item flux) produce a negative size trend in
the item-derived fluxes? Two mechanisms, both stated before looking at any effect:

- **H_W (width coverage).** van Calcar 2019 (9 of the 19 item units) divides the river into 3-12 sections and sums
  the per-section counts; the paper gives no observation-track width and no R/O scaling. If each section is wider
  than what an observer on a bridge actually sees (a ~15 m track in the same group's 2018 Saigon protocol), sections
  on wide rivers are under-counted by F = s / w_obs, s = W / n. C treated these rows as full-width (F = 1).
  Kuizenga 2023, van Emmerik 2023 (same protocol family, R/O scaling), Jia 2025, Aisyah 2022 (65 m, 6 segments
  across the full width), and the narrow rivers (Odaw, Pulauan, Bago) get F = 1. Pogojeva stays a lower bound.
- **H_A (annualisation).** C1 leaves a design-dependent bias (single-day campaigns land low) and applies an ERA5
  seasonal factor that ground truth does not support (k ~ 0.05). If short campaigns / extreme ERA5 factors are
  concentrated on large rivers, C1 under-estimates large rivers.

# 2. Quantities (model-free), unit level

Units: the 19 `items_C` units of combined_U3_units_v2.csv, same rows as U3 (match ok/ok_multi, not event-targeted,
items_yr present). Row values -> unit value = median over the unit's rows (as in U3).
Size covariate: x = log10(Q / 100), Q from workstreamS/q_targets.csv (compiled blind in Workstream S), unit = mean x.

- **e_A** (expected log10 error of the C1 annual value vs truth) = b_C0(design) + log10(A_factor), where b_C0 is the
  pooled group-median bias of the naive estimate by design in annualisation_scores.csv (D1 -0.41, D3 -0.36, D7 -0.22,
  D14 -0.13, D30 -0.04, M2 -0.04, M3 -0.03; full_year 0) and A_factor is the ERA5 multiplier C1 applied
  (truth k ~ 0, so the ERA5 multiplier is error, not signal).
- **e_W** = -log10(F), F = max(1, (W / n) / w_obs) for van Calcar rows, 1 otherwise. W from van Calcar Table 1 /
  supplementary xlsx. n = number of constant runs in the 20-bin cross-section distribution of the supplementary xlsx
  (adjacent bins within 0.05 % are one run), capped at 12 (paper's maximum); a smooth (interpolated) profile then
  gives 12. Sites without a profile (Rhone Arles, Saigon 'Saigon'): n = 7.5 (midpoint of 3-12).
  w_obs = 15 m primary (van Emmerik 2018, same group, 12 m bridge); sensitivity 30 m.
- Report OLS slopes (unweighted, unit level, 90 % CI from t) of e_A, e_W(15), e_W(30) and e_A + e_W(15) on x.

# 3. Model-free decision (written down before section 5)

- C "can explain" the flattening only if the slope of e_A + e_W(15) on x is <= -0.10 dex per decade of Q.
  (The excess trend to explain is ~-0.19 dex per decade of Meijer flux; a mechanism at least half that size is needed.)
- H_A counts as a candidate by itself if slope(e_A) <= -0.05; H_W if slope(e_W(15)) <= -0.05.

# 4. Corrected rules (defined now, applied in section 5 whatever the answer to section 3)

- **R_A** = C3 of the C pre-registration with k = 0: items_yr = items_per_day x 365.25 x 10^(-b_C0(design)).
  This is the family with the best held-out score in C (0.375 vs 0.392 for C1). Adopting it as primary would be a
  declared deviation from C's parsimony choice; it is proposed only if H_A is a candidate (section 3).
- **R_W15 / R_W30** = multiply van Calcar rows by F (w_obs 15 / 30 m), add sigma_W = 0.15 dex. Not adoptable as a
  rule on slope grounds: only source evidence (the authors' code or confirmation that section counts were not scaled
  to the section width) can make it primary. Reported as the plausible maximum of H_W.
- R_A + R_W15 combined.

# 5. Unblinding (after section 3 is written in W_final_report.md)

For primary (C1), R_A, R_W15, R_W30, R_A+R_W15: rebuild the U3 unit table (B v2, E0_mass_v2 unchanged), run the
pooled Tobit (as v3_U3_tobit.py, 500 bootstrap draws) without/with items, the items-only Tobit slope, and the item
excess trend of v3_U3_tobit_review.py section 3. No parameter is changed after this point.

**Promotion of the 85-unit fit to primary** requires all of: (a) the rule used is adoptable on model-free grounds
(section 4); (b) |slope with items - slope without items| < 0.05; (c) |item excess trend| < 0.10 dex per decade of
Meijer flux. Otherwise the 66-unit fit stays primary and the 85-unit fit stays a sensitivity.

# 6. Change log
- 2026-12-12: frozen as written.
