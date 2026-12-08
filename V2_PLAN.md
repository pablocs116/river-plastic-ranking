# V2 plan — river-plastic-ranking

> **2026-12-08: superseded as the project direction by `V3_PLAN.md`** (build a harmonised observation
> database, then re-validate). V2 is complete; its methods and outputs carry over.

Working plan for v2 of this repo. **Read this together with `CLAUDE.md` and `DEV_NOTES.md` before touching code.**
Work top to bottom: each phase depends on the one before it. Tick boxes as you go and log decisions in `DEV_NOTES.md`.

## 0. Goal and ground rules

**Goal:** a recalibrated global river-plastic ranking that (a) is built on correctly matched observations, (b) uses better data, and (c) adds covariates that explain known misses (Rio Motagua above all), evaluated with honest out-of-sample validation.

**Ground rules**
- Work on a branch `v2`. Never overwrite v1 outputs: v2 outputs go in `data/processed/v2/` and `results/v2/`.
- New logic goes in scripts or `src/` modules, not only in notebooks. Notebooks call them.
- Always run Python with the project venv (`.river-env/bin/python`, see `CLAUDE.md`). If an output is all NaN, suspect the interpreter first.
- Do not scan `data/raw/` blindly (~234 GB; `MERIT_Hydro.zip` alone is ~196 GB).
- Small reference tables that are *hand-curated* (e.g. geocoded observation sites) go in `data/reference/`, which **is committed**. Add a `.gitignore` exception if needed.
- Every new covariate must beat the current model in cross-validation (Phase 2) before it goes into the final ranking.

---

## Phase 1 — Fix the observation matching (BLOCKER)

### The bug
`scripts/build_observed_flux_s3.py` matches each Meijer 2021 Table S3 observation to an outfall **by Meijer's modelled emission value** (`rel_err` < 5 %), not by location. Result in `data/processed/observed_flux_matched_S3.csv`: **0 of 66 observations are matched to an outfall in their own country**. Examples: Elbe → Bangladesh, Weser → India, Motagua → Philippines, Tokyo → Nigeria, Oita and Aomori → the same outfall in Sierra Leone.

### Impact
- The plain log-log calibration (slope ≈ 0.71) is roughly fine, because `model_annual` comes from S3 itself.
- **Everything that uses a covariate at the matched outfall is wrong.** That covers notebook 08: nightlight ΔNL, WaW 3.0 `plastic_pct`, the high-income fix and the country fixes. The nightlight coefficient (−0.008), the ΔR² (+0.02), `final_ranking_v2.csv` and every figure derived from them must be treated as invalid until re-run.

### Tasks
- [x] **1.1** Create `data/reference/s3_observation_sites.csv` with columns `name, country, site_type, lat, lon, n_outfalls_expected, source, notes`.
  - `site_type` is `river` (single river: Eems, Weser, Elbe, Chao Phraya, Thachin, Mae Klong, Bangpakong, Bang Taboon, Motagua, Seine, Rhone, Tiber, Rhine, Cengkareng, Jones Falls, Saigon, Llobregat, Besòs) or `region`.
  - **The 37 Japanese entries are prefectures, not rivers.** S3 gives prefecture totals, so they must be matched to the *sum of all outfalls on that prefecture's coast*, not to one outfall.
  - Get coordinates from Meijer 2021 SI / original sources where possible; record the source per row.
  - Motagua: S3 refers to the main stem. Note the Las Vacas tributary and El Quetzalito (mouth, ~15.725 N, −88.230 W) separately in `notes`.
- [x] **1.2** New script `scripts/match_observations_by_location.py`.
  - For each `river` site, snap to the nearest outfall in `river_outfalls.csv` within 25 km. If there are several candidates, prefer the largest upstream area or discharge.
  - For each `region` site, sum all outfalls inside the prefecture polygon (GADM level 1, or Natural Earth admin-1 10m).
  - Output `data/processed/v2/observed_flux_matched_v2.csv` with `match_method`, `match_distance_km` and `n_outfalls`.
- [x] **1.3** Assertions (fail loudly):
  - The country of every matched outfall equals the S3 country.
  - Distance is ≤ 25 km for river sites.
  - No two river sites share one outfall.
  - Print a match report.
- [x] **1.4** Re-run the notebook 08 calibration on the corrected matches. Report the old vs new coefficients, R² and LOO residuals. Write down in `DEV_NOTES.md` whether the nightlight term survives.
- [x] **1.5** Check the monthly coverage per site and keep `n_months` as a quality weight. Two cases to watch:
  - Motagua is 7 months annualised and probably misses the rainy-season peak.
  - Kuantan is 1 month: consider excluding it, or down-weighting it.

---

## Phase 2 — Evaluation framework (before adding anything)

- [x] **2.1** `src/eval/cv.py`:
  - Leave-one-out and **grouped k-fold by country**. Japan has 37/64 points and dominates, so grouped CV is the honest metric.
  - Metrics: log₁₀ RMSE, R², Spearman ρ, slope.
- [x] **2.2** Baselines to beat:
  - (a) raw Meijer;
  - (b) log-log calibration;
  - (c) log-log + corrected-match nightlight.
- [x] **2.3** Robustness variants:
  - Huber/robust regression;
  - country random intercept (mixed model);
  - Japan down-weighted to one effective group;
  - bootstrap CIs on coefficients.
- [~] **2.4** External checks (framework + Motagua/Klang done; interceptor catch values TODO) (not used in fitting). Store them in `data/reference/external_checks.csv` with source, date and caveats:
  - **Rio Motagua:** TOC claims "up to" ~20,000 t/yr (method unpublished). The model gives ~232 t/yr at the mouth.
  - **Interceptor catches as lower bounds:** 006 Las Vacas and 021 El Quetzalito (Guatemala), Klang (MY), Kingston (JM), Ozama (DO). Catch is *total waste including organics*, so it is only a loose bound on plastic.
  - **Pasig (Manila):** strongly overestimated; river mouths act as temporary sinks (van Emmerik et al. 2020).
  - Report each check as a residual. Don't optimise for it blindly.

---

## Phase 3 — Data quality improvements

- [x] **3.1** (done; finding: the fix rescaled by our own 50 % placeholder - dropped, see DEV_NOTES) Replace the hard-coded `high_income` list in notebook 08 with the World Bank income classification (by ISO3, in a versioned CSV).
- [x] **3.2** (done 2026-12-08: NE 10m is the default in `build_outfall_predictors`; 2/31,819 unassigned; calibration unchanged, see DEV_NOTES) Country assignment: use Natural Earth **10m** (not 110m) or GADM. Re-check the 1,944 outfalls that are still unassigned.
- [x] **3.3** (MSW-generation year only; composition year not reported) WaW 3.0: document year coverage per country. Flag countries whose waste data predates 2018.
- [x] **3.4** MERIT coverage (done 2026-12-08: 84 % exact / ~100 % snapped; see DEV_NOTES): extract the missing tiles so the elevation/slope/upstream-area coverage goes up from ~30–43 %. See `CLAUDE.md` → MERIT pipeline.
- [x] **3.5** (done 2026-12-08: units fixed (m/day), full 2015–2025, upstream via HydroRIVERS; rejected as a covariate, see DEV_NOTES) ERA5-Land: make sure runoff forcing covers 2015–2025 and is aggregated *upstream*, not only at the outfall pixel.

---

## Phase 4 — New covariates (each one tested in Phase 2)

Priority order:

| # | Covariate | Why | Data (license) | How to build |
|---|---|---|---|---|
| 4.1 | **Dumpsite / landfill pressure** | Motagua: the Guatemala City AMSA landfill (zona 3) sits on the Las Vacas river. Meijer only models diffuse mismanaged waste | OSM `landuse=landfill` (ODbL); Cottom, Cook & Velis 2024 *Nature* macroplastic inventory (open); Waste Atlas (partial) | For each outfall: landfill area or mass within X km of the upstream channel network, weighted by distance along the channel |
| 4.2 | **Flood flashiness** | Transport is event-driven: about 50 % of plastic moves in 7–12 % of the time (Mani et al. 2026) | ERA5-Land daily runoff (already in repo; CC BY) | Upstream P95/P50 runoff ratio, or mean annual max over 2015–2025 |
| 4.3 | **Along-channel distance** to the coast for upstream population and cities | Inland megacities (Guatemala City is >250 km upstream along the channel) get decayed to ~0 by straight-line distance | MERIT Hydro / HydroRIVERS (already in repo) | Recompute probability-to-sea with flow-path length |
| 4.4 | **Finer population and urban extent** | Replace coarse population with gridded data | GHS-POP 2025 or WorldPop (CC BY) | Upstream population within the catchment |
| 4.5 | **Subnational waste management** | The national WaW figure hides city/rural differences, which nightlights only approximate | Cottom 2024 municipal uncollected waste; nightlight as fallback | Replace or complement ΔNL |

**Acceptance per covariate:**
- Grouped-CV RMSE improves, or at least doesn't get worse, and Spearman ρ holds.
- The coefficient sign is physically plausible.
- The Motagua residual shrinks.
- No new large outlier appears among the 64 observations.

Log every attempt, including failures, in `DEV_NOTES.md`.

**Primary fit (2026-12-08, after red-teams 1–6):** seasonally corrected, precision-weighted (`src/v2/primary.py`); all Phase 4/5 outputs regenerated with it.

**Status (2026-12-08):** 4.1 landfill **rejected** (negative sign in all variants; OSM
landfills proxy good waste management), 4.2 monthly seasonality proxy **rejected**, ERA5
runoff (3.5) **rejected**. 4.3–4.5 not started. See DEV_NOTES.

---

## Phase 5 — Outputs

- [x] **5.1** (done 2026-12-08; 4.1 landfill rejected so the model is final as is; see DEV_NOTES for the median-vs-mean caveat) `data/processed/v2/ranking_v2.csv`: all outfalls, with the final estimate, 95 % CI and rank. Also include the change vs Meijer and vs v1.
- [x] **5.2** (done 2026-12-08: 8 cities = 15–18 % Meijer vs 4–6 % v2; see DEV_NOTES) **The Ocean Cleanup 30 Cities view**: aggregate outfalls per coastal city (radius or catchment-based) and compute each city's share of the global total under Meijer vs v2.
  - Announced cities so far: Panama City, Mumbai, Manila, Montego Bay, Jakarta, Kuala Lumpur, Bangkok, Los Angeles.
  - Add a "candidates for the remaining cities" list: high-ranked v2 cities not yet announced.
  - v1 (before the matching fix) already suggested the 8 announced cities cover ~8 % of global emissions under the recalibration vs ~20 % under Meijer. Confirm or revise this.
- [x] **5.3** (done 2026-12-08: notebook 10; obs 1,073 vs v2 89 vs TOC 20,000 t/yr; no covariate closes the gap) Motagua case study notebook: model vs interceptor catches vs TOC claims, and how much each new covariate closes the gap.
- [x] **5.4** (done 2026-12-08: README + methods.md rewritten; v2 figures in notebook 11 → `results/figures/v2/`; v1 figures kept in notebook 09) Update `README.md`, `methods.md` and the figures. Remove claims that depend on the old matching.
- [ ] **5.5** Archive v2 processed outputs on Zenodo (new version of the existing deposit).

---

## Open questions

- Is the Caribbean river in Mani et al. 2026 ("Three rivers to the test") the Motagua? If so, its measured flux strongly constrains the 20,000 t/yr claim. Check the paper's site list first.
- Can we get interceptor catch time series from The Ocean Cleanup (Motagua 006/021, Klang, Kingston)? These would allow a censored-regression (Tobit) lower-bound term.
- Should Japan be modelled as a separate regime? Without Japan the slope is ~0.98 vs ~0.76 with it.

## Definition of done
- [x] Phase 1 assertions pass and the old vs new comparison is documented.
- [ ] Grouped-CV table comparing every model variant is in `results/v2/`.
- [ ] Final ranking with CIs, the 30 Cities view and the Motagua case study are committed (code and notebooks) and archived (data).
- [ ] README reflects v2. v1 results are still reproducible.
