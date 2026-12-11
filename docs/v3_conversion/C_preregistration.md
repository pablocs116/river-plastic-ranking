# Workstream C pre-registration: point-in-time counts and snapshots -> annual flux

Status: FROZEN 2026-12-11 before any validation error was computed (SHA-256 of this file is posted in the project
thread and recorded in C_final_report.md). Changes after freezing go to the changelog at the end, dated, with the
reason, and are reported as deviations.

Author: Claude (project thread "Pasar conteos puntuales a flujo anual"), for Pablo.

## 0. Blinding statement

- The design below uses only: the blinded agent pack (`docs/v3_conversion/agent_pack/observations_blinded.csv`),
  the existing pipeline code (`scripts/v3_qc.py`, `scripts/v2_seasonality_checks2.py`), long observational series
  already in `data/raw/v3/manual/`, and the HydroRIVERS/ERA5 basin climatology. From `site_matches.csv` only the
  columns `obs_id, outfall_idx, match_status, site_HYRIV_ID, site_upland_km2` were read (to locate ERA5 basins).
- No Meijer 2021 / Lebreton 2017 / other model value was looked at while designing the rule, and none is used to fit
  anything. Ground truth = long, continuous observational records only.
- Disclosed prior knowledge: the brief and project memory state the aggregate results "converted values sit 0.63 dex
  below weighed values relative to Meijer" and "visual counts sit ~1.1 dex below Meijer". These were known before
  this design. The rule below does not use them, and the selection criterion (section 5) is fixed in advance and
  uses ground truth only.
- What was inspected before freezing: column structure, date ranges and sample counts of the validation series.
  No campaign simulation, no ERA5 factor for a validation series, no error metric was computed.

## 1. Scope

Targets (from the agent pack, primary rows):
- 44 item-count rows (`quantity = items`): items/h or items/day from bridge visual counts, cameras, tracks.
  Output of C: **annual item flux** `items_yr` with a 5-95 % range. Mass needs Workstream B (m_item) and E (R_vis):
  final mass = items_yr x m_item(B) x R_vis(E).
- 39 mass rows with coverage `snapshot` (30) or `partial` (9): today annualised by `season_factor_era5` (ERA5 k = 1).
  C validates that rule and attaches an annualisation uncertainty to them.

Components of the conversion, applied in this order:
1. **Hours -> days**: items/h x 24 (rate assumed constant over 24 h; see D below). items/day used as is.
2. **Width (W)**.
3. **Day/night (D)**.
4. **Season / campaign length (A)**: the annualisation rule chosen in section 5.
5. **Tidal (T)**: flag only in the primary rule; sensitivity only.

## 2. Components W, D, T (assumption-based, not validated here)

- **W (width coverage).** If the source scaled its counts to the full river width, nothing changes. If the value is
  for an observed strip of known fraction f < 1 and was not scaled, multiply by 1/f and add sigma_W = 0.15 dex.
  If the observed width share is unknown (`width_covered_frac` empty) for a visual/track count, the value is a
  **lower bound** (`capture_device_lower_bound = y`), handled by the existing censoring. Current rows: jia2025 is
  already scaled (Eq. 2) -> no change; pogojeva2023 (3 rows) -> lower bound.
- **D (day/night).** Visual counts are daytime only; no published day:night flux ratio exists
  (docs/day_night_river_plastic_literature_review.md). Primary rule: factor 1, with an added uncertainty
  sigma_D = 0.15 dex (x1.4 at 1 sigma) for daytime-only methods (surface_visual, camera without night coverage).
  Sensitivity: sigma_D = 0 and 0.30.
- **T (tides).** Rows at tidal sites where the count is gross (both directions) or ebb-only are flagged
  `tidal_flag = y` (requiron2022, jia2025, hurley2025 Bago, schreyers2024 Saigon, vancalcar2019 Saigon / Chao Phraya /
  Klang, aisyah2022 Citarum mouth). No correction in the primary rule. Sensitivity: x 0.27 (net = 20-33 % of total
  transport, Schreyers et al. 2024 HESS, Saigon) on flagged rows.

## 3. Validation series (ground truth), fixed list

All series below are used; none is dropped after results are seen. Grouping for leave-one-group-out (LOGO) in [ ].

| id | data | variable | resolution | group |
|---|---|---|---|---|
| TR-OZ | Three Rivers (Mani 2026) camera, Rio Ozama 5.5 km | items/day, kg/day (net, width-corrected) | daily, 2022-02 to 2025-02 | [Ozama] |
| TR-UM25 | Three Rivers, Umgeni 2.5 km | idem | daily | [Umgeni] |
| TR-UM025 | Three Rivers, Umgeni 0.25 km | idem | daily | [Umgeni] |
| TR-CP | Three Rivers, Chao Phraya 55 km (tidal) | idem | daily | [ChaoPhraya] |
| KR | KRAKE trap, Rhine Cologne (Gnann 2026), relevancy = 1 | items, g per 14-day sample | 14 days, 2022-09 to 2024-01 | [Rhine] |
| TW-MI/PR/GW | Baltimore Trash Wheels (Mister, Professor, Gwynnda) | t (dumpsters) spread uniformly over the days since the previous dumpster | ~days-weeks | [Baltimore] |
| CC-xx | Clean Currents Coalition, 8 rivers | kg plastic per month (sum over devices) | monthly | one group per river |

Truth for a series-year: 12 consecutive calendar months starting at the first month with data; a series-year
counts if >= 9 of its 12 months have data (daily series: >= 10 valid days in the month); truth = mean of the monthly
mean daily rates x 365.25 (missing months are skipped, not filled). Non-positive truth (possible for net tidal
series): series-year dropped (reported). Negative daily values are kept (net flux).

ERA5 basin for each series: the outfall_idx of the matching DB observation (mani2026_ozama/umgeni/chaophraya,
gnann2026_trap, trashwheel_mister/gwynnda, cleancurrents_*); Professor Trash Wheel (no outfall) uses the Jones Falls
basin (adjacent, same climate). Multi-outfall matches use the first outfall, as in v3_qc.py.

## 4. Campaign designs (simulated) and mapping of target rows

Campaigns are drawn from each series-year, every possible start (daily series) or every sample/month (coarse series):
- **D1, D3, D7, D14, D30**: L consecutive days (only from series with resolution <= L; KRAKE only D14; Clean Currents
  only D30 = one calendar month; Trash Wheels D7 and up). A campaign must have all its days valid.
- **M2, M3**: one D1 visit (D14 for KRAKE, one month for Clean Currents) in each of 2 or 3 distinct calendar months
  >= 2 months apart; 2000 random draws per series-year (seed 42).
Campaign estimate = mean daily rate of the visited days, x 365.25, then the family correction (section 5) with the
campaign's calendar months.

Target rows map to a design by `months_sampled` and `n_sampling_days`:
- >= 2 distinct months -> M2 (2 months) or M3 (>= 3 months);
- 1 month: n_sampling_days 1 -> D1; 2-4 -> D3; 5-10 -> D7; 11-20 -> D14; > 20 -> D30; unknown -> D1 (conservative).
- van Calcar 2019 rows have no dates: months from the notes, days unknown -> D1 per month (M2/M3 if several months);
  12 months listed -> treated as full year (no A correction).

## 5. Annualisation families, fitting and selection

- **C0 naive**: A = campaign rate x 365.25.
- **C1 ERA5, k = 1** (current pipeline): A = C0 / S, S = mean ERA5-Land basin runoff of the campaign's calendar months
  / mean of the 12 months (2015-2025 climatology).
- **C2 ERA5, k free**: A = C0 / S^k; k fitted on the training groups by minimising the median absolute log10 error
  over all their campaigns (grid k = 0, 0.05, ..., 2), held out by LOGO.
- **C3 bias-corrected**: the better of C1/C2 plus a design-specific shift b(design) = minus the median log10 error of
  the training groups for that design (LOGO). Motivation: flux is right-skewed, so short campaigns are expected to
  land below the annual mean more often than above it.

Metric: for each group and design, the median |log10(A / truth)| of its campaigns (MdAE); then the median over
groups (each group weighs equally). Primary score = mean of that over designs D1, D3, D7, M2 (designs the group
cannot produce are skipped). Also reported: median signed error (bias), share within 2x and 3x, 5-95 % of the
error.

Selection: the simplest family (order C0 < C1 < C2 < C3) whose primary held-out score is within 0.02 dex of the best.

## 6. Uncertainty attached to each annualised value

For the chosen family and each design class: 5th and 95th percentiles q5, q95 of the pooled held-out log10 errors
(each group weighted equally). Annualised value A; range lo = A x 10^(-q95), hi = A x 10^(-q5).
sigma_A = (q95 - q5) / 3.29. Total sigma_obs = sqrt(sigma_existing^2 + sigma_A^2 + sigma_W^2 + sigma_D^2).
For mass snapshot/partial rows the existing sigma_obs (reported bounds or tier median) is kept and sigma_A is added
in quadrature.

## 7. Unblinded tests (only after freezing and after section 5 is run)

- **U1 (mass snapshots)**: rerun v3_revalidate / v3_revalidate2 with the chosen rule and sigmas for the 39 mass
  snapshot/partial rows; report offset, slope and rank statistics vs the current pipeline (C1, no sigma_A).
- **U2 (items, scale-free)**: Spearman rank correlation between annual item flux and Meijer 2021 (and the other
  models in v3_other_models.py) across item units, raw items/h vs annualised items/yr. Scale-free: independent of
  the item mass, so it does not wait for Workstream B.
- **U3 (combined mass)**: with Workstream B's m_item and E's R_vis, the full re-test (done jointly with B).

Negative result criterion: if the held-out 5-95 % range for D1 is wider than +/- 1 dex, single-day snapshots carry
no more than order-of-magnitude information on annual flux; this is reported as a result, not hidden.

## Changelog

- 2026-12-11: frozen.
- 2026-12-11 (after the validation run, BEFORE any unblinding; clarifications, not tuned on model values):
  - A1. Trash Wheels have no daily resolution, so their M2/M3 visits are D7 blocks (the frozen text named D1 visits
    for daily series, D14 for KRAKE and months for Clean Currents, and was silent on Trash Wheels).
  - A2. For Three Rivers and KRAKE the primary variable is items; kg is reported as a secondary check (the table in
    section 3 listed both without saying which one scores).
  - A3. Three Rivers Umgeni 0.25 km and Chao Phraya 55 km produced no series-year with >= 9 valid months, so they
    contribute nothing (by the section 3 rule, not by choice).
  - A4. Rows whose campaign deliberately targeted a flood event (vanemmerik2023 *_flood) are not random-day
    campaigns, so the design-based annualisation does not apply: they get no items_yr; their unit's baseline rows are
    used. Decided from the sampling design stated in the source, before unblinding.
