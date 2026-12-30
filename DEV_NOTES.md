# River Plastic Ranking — Development Notes

## Project Goal

Re-run Meijer et al. (2021) with updated inputs (WaW 3.0 waste, nightlight proxy), calibrate against observations, diagnose structural overestimation, and produce an updated global ranking.

---

## Phase 1: Search (Done)

Established that Meijer overestimates. Linear calibration: slope=0.72 [0.55, 0.88], R²=0.57 (n=64). Confirmed by Mani et al. (2026). Key vulnerability: only 64 calibration rivers, 58% Japanese.

## Phase 2: Diagnose & Improve (Done)

### Key Diagnostics

1. **No single model term explains the overestimation** — Partial correlations of P(O), P(M), log(W×PR) with log(obs/Meijer) are all ~0 when controlling for emission magnitude. Slope < 1 is a *structural* feature of the multiplicative cascade, not a broken parameter.

2. **P(O) retention is nearly inert** — ι=0.999, μ=0.99 → P(O)≈1 for all rivers. Optimizing P(O) params drops ι→0.91, μ→0.90, adds retention, but R²=0.51 (worse than log-log calibration at 0.60). Catchment-level approximation limits parameter optimization.

3. **Plastic fraction is the biggest input error** — Meijer assumed 12% constant. WaW 3.0 ranges 1.6–30% per country. This alone reorders the top 20: Malaysia rises 2x (24% vs 12%), Philippines drops 0.88x (10.5% vs 12%), Cameroon drops 0.28x (3.3% vs 12%).

4. **Nightlight signal survives controlling for mismanagement** — r=-0.35 (p=0.005) with log(obs/Meijer); partial r=-0.34 (p=0.017) controlling for mismanaged_pct. Not just a Japan artifact — developed-country rivers are systematically more overestimated.

5. **Waste data is 9 years newer** — Jambeck (2015) → WaW 3.0 (2024). Precip update (WorldClim → ERA5-Land) adds no new information (r=0.74, no climate trend 2015-2025, p=0.26).

### Data Quality Fixes

| Fix | Rivers | Impact | Physical basis |
|---|---|---|---|
| Endorheic → zero | 45 | Remove inland drainage | Cannot emit to ocean |
| High-income mismanaged 50%→3% | 2,147 | Reduces HI emissions ~17x | USA/UK/Italy etc. don't have 50% mismanagement |
| Nearest-country spatial join | 9,042 | Enables plastic correction for 82% of unmatched | Coastal outfalls missed country polygons |

Country coverage: 65.5% → 93.9% after fixes.

---

## Phase 3: Improved Model (Done — Notebook 08)

### Correction Pipeline

1. **Data quality fixes** (endorheic, mismanagement defaults, country assignment)
2. **Plastic fraction correction**: Replace Meijer's 12% with WaW 3.0 country-specific values
3. **Observational calibration with nightlight**: log₁₀(obs) = 0.540 + 0.761 × log₁₀(E) − 0.008 × ΔNL

### Nightlight-Adjusted Waste

Within-country nightlight deviation (ΔNL = river NL − country mean NL) captures waste management quality:
- Spearman ρ = −0.38 (p=0.006) with log(obs/Meijer residual)
- Urban rivers (high NL) have 1.2x lower emission per 10 NL units above country mean
- Adds ΔR² = +0.019 over log-log calibration alone (0.589 → 0.608)
- Physical mechanism: better waste collection in urban areas reduces effective mismanaged_pct

### Final Results

| Model | Total (ton/yr) | Top 100 | Top 1000 | n80 |
|---|---|---|---|---|
| Meijer (2021) | 1,005,984 | 34.4% | 71.8% | 1,659 |
| **This work (full)** | **889,196** | **16.4%** | **50.7%** | **4,407** |
| Without Japan | 668,824 | — | 68.0% | 1,991 |

### Bootstrap Uncertainty (n=2000)

| Metric | Median | 95% CI |
|---|---|---|
| Top 1000 concentration | 51.1% | [36.3%, 66.2%] |
| Rivers for 80% | 4,341 | [2,184, 7,731] |
| P(top1000 < 71.8%) | 99.8% | — |
| P(n80 > 1,659) | 99.8% | — |

### Top 5 Updated Ranking

| # | Country | Lat | Lon | Meijer (ton/yr) | Updated (ton/yr) | Ratio |
|---|---|---|---|---|---|---|
| 1 | MYS | 3.0 | 101.4 | 12,816 | 5,952 | 0.46 |
| 2 | IND | 19.3 | 72.9 | 13,433 | 5,713 | 0.43 |
| 3 | PHL | 14.6 | 121.0 | 62,592 | 5,636 | 0.09 |
| 4 | PHL | 14.7 | 120.9 | 12,398 | 4,092 | 0.33 |
| 5 | BGD | 23.2 | 90.6 | 6,222 | 3,582 | 0.58 |

### Japan Sensitivity

Without Japan (n=27): slope=0.977, R²=0.756. Total=668,824, top1000=68.0%, n80=1,991. Direction holds but concentration is weaker. Japan is the main driver of the overestimation signal.

---

## ERA5-Land Assessment (Not Used)

*(V2 note: the unit diagnosis below was wrong, values are m/day; see "V2 Phase 3.5".)* ERA5-Land monthly runoff extracted from existing .nc file. Units are meters/month. After conversion to mm/yr, values are ~35 mm/yr vs existing ~1019 mm/yr in feature matrix — unit mismatch with existing data. Correlation r=0.74, no significant trend (p=0.26). **Decision: not used** — doesn't add information beyond WorldClim.

---

## Meijer Model Parameters (Run 5, R²=0.71)

| Param | Symbol | Value | Role |
|---|---|---|---|
| Precip coeff | α | 1.5E-4 | P(M) = min(P×α, 1) |
| Wind coeff | β | 0.02 | P(M) += min(W×β, 1) |
| Slope threshold | ζ | 0.4 | P(R) = ν × min(ε×S + ζ, η) |
| Slope upper | η | 1.0 | clips slope probability |
| Stream order coeff | θ | 1.0E-4 | P(O) = min(θ×SO + ι, 1) × min(κ×Q + μ, 1) |
| SO lower threshold | ι | 0.999 | minimum SO probability |
| Discharge coeff | κ | 5.0E-8 | scales Q contribution |
| Q lower threshold | μ | 0.99 | minimum discharge probability |
| Landuse coeff | ν | 0.75 | scales landuse roughness |

Note: `baseline.py` PARAMS_S9 values (epsilon=0.01, tau=0.005, theta=0.07, iota=0.01, kappa=0.001, mu=0.95) do NOT match Run 5 — they are a separate catchment-level parameterization. The code was never executed end-to-end.

---

## Data Inventory

| Dataset | Vintage | Status | Coverage |
|---|---|---|---|
| Meijer 2021 shapefile | 2021 | Done | 31,819 outfalls |
| HydroRIVERS v10 | — | Done | 31,792/31,819 |
| WorldClim v2.1 precip | 1970-2000 | Done | 31,819/31,819 |
| WaW3.0 country waste | 2024 | Done | 29,875/31,819 (93.9%) |
| ERA5-Land runoff | 2015-2025 | Upstream (V2 3.5); not a covariate | Units were m/day, now fixed |
| VIIRS VNL v2.1 | 2021 | Done | 31,710/31,819 |
| MERIT Hydro | — | Blocked | NaN (on other PC) |
| LandScan population | — | Not needed | Ratio approach |
| Jambeck 2015 waste | 2015 | Not needed | Ratio approach |

---

## Reproducibility Rebuild (2026-07-01)

The full notebook pipeline now executes end-to-end **locally on 7.6 GB RAM** and produces
its figures/tables. The OOM (notebook 02 loading the 1.5 GB HydroRIVERS gdb) was resolved
by moving heavy geo sampling into memory-bounded scripts:

- `scripts/sample_hydrorivers_at_outfalls.py` — tiled bbox nearest-reach join
  (reproduces the original exactly: 31,792/31,819 matched, 45 endorheic)
- `scripts/sample_viirs_at_outfalls.py` — VIIRS nightlight sampling (11.6 GB raster,
  windowed reads)
- `scripts/build_observed_flux_s3.py` — regenerates the 64-river calibration set from the
  hardcoded Meijer Table S3 values + shapefile
- notebook 02 now reads these pre-extracted CSVs; ERA5 cell skipped (unused; OOMed on the
  1.2 GB .nc)

Executed: 02, 04, 05, 06, 07, 08, 09 (all `*_executed.ipynb` committed with outputs).
Publication figures (fig1-8) in `results/figures/`. Meijer total verified 1,005,984 t/yr
(unchanged). Extra deps beyond the geo stack: scikit-learn, xgboost, cartopy, netCDF4
(all in requirements.txt).

Order to reproduce from raw data: sample_hydrorivers → sample_viirs → build_observed_flux_s3
→ nb02 → nb04/05/06 → nb07/08 → nb09.

---

## Strategic Decision (2026-06-30)

### The validation angle is data-walled — do not pursue it as the headline

The central "models overestimate top emitters by 1.7×" claim is **fragile**: removing
Japan (58% of the 64 calibration rivers) moves the calibration slope from 0.71 → **0.977**
(R²=0.76) — i.e. the overestimation effect is carried almost entirely by Japanese rivers.

A 2026 literature scan confirmed this is a **field-wide evidence gap**, not just ours:
- **South America**: no field-measured annual mass-flux observations suitable for
  validation. Only microplastic concentrations or modeled estimates (e.g. Amazon ~38,900
  t/yr, modeled).
- **Africa**: at most 1–2 candidates — Odaw, Ghana (macroplastic transport monitoring,
  reported items/h → needs mass conversion); Umgeni, South Africa (Mani et al. 2026,
  surface/daylight-only, not directly comparable).
- **SE Asia** (already represented): Klang, Malaysia (~4,234 t/yr, 2025); Mahiga Creek,
  Philippines (2023). Convertible but don't break Japan's dominance.

### Prior art / competitive landscape (novelty check)

| Work | What it is | Does it scoop us? |
|---|---|---|
| Meijer et al. 2021 (Sci Adv) | The deployed 31,819-outfall ranking; constant 12% plastic fraction | This is what we correct |
| Country-specific riverine contributions (2023, STOTEN) | "R2O" country-level model + HDI, 161 countries | No — coarser, country-resolution, different architecture |
| Rivers of plastic (Ma et al. 2024, Env. Pollution) | New socio-economic + topographic model, seasonal | No — a new model, not a Meijer correction; signals the field is active |

**Verdict:** the specific contribution — substitute WaW 3.0 country-specific plastic
fractions for Meijer's constant 12% and re-rank the operational outfall ranking — appears
**unclaimed**. BUT the *concept* (country waste composition matters) is well-established;
novelty is narrow and applied. Building a new model would lose to better-resourced groups.

### Chosen direction: short paper around the *operational* ranking

Frame: *"An updated and uncertainty-aware correction to the operational global river
plastic ranking: country-specific waste composition reorders priority rivers, but the
evidence base cannot yet confirm the result."*

- Differentiator is **operational, not academic**: Meijer 2021 is the ranking actually
  deployed (TOC 30 Cities). Competing 2024 models aren't used yet.
- Packages all three honest findings: WaW 3.0 substitution (concrete) + reordering
  (decision-relevant) + validation gap (call to action).
- Target venue: Brief Communication / Correspondence — *Marine Pollution Bulletin*,
  *Environmental Research Letters*, or a *Nature* journal Correspondence/Matters Arising.
  NOT a flagship — flagship is off the table without field data that doesn't exist.

### Parallel non-publication move

Contact The Ocean Cleanup directly for their interceptor field data (capture rates on
top-ranked, including non-Japanese, rivers) — the one thing that could revive validation.

### MERIT status (resolved 2026-06-30)

MERIT extraction now works (`merit_extracted.csv`: elv ~29.5%, slp ~18.6%, upa ~43.3%;
slope fixed). BUT MERIT data is **not wired into the model** and, where it overlaps,
correlates only weakly with the calibration ratio (|r| ≤ 0.13). It does not change results
and is not needed for the short paper. Leave as documented groundwork.

---

## Next Steps

1. Draft the short-paper framing (see `docs/paper_outline.md` → "SHORT-PAPER VERSION")
2. Verify/convert candidate non-Japan points (Klang, Mahiga Creek, Odaw) — optional, for spread
3. Build the one essential figure: top-20 reordering (Meijer 12% vs WaW 3.0)
4. Outreach email to The Ocean Cleanup for interceptor capture-rate data

---

## Release Checklist (do NOT release yet)

Current state (2026-06-30): **no official release exists.** Only the raw-data deposit is
published. Do not tag code or mint a results DOI until the short-paper analysis is locked —
the numbers will be regenerated from the recovered raw data first.

| Artifact | Status | DOI |
|---|---|---|
| Raw input data (Zenodo, Dataset) | ✅ published 2026-06-22 | 10.5281/zenodo.20793131 |
| Code release (git tag → Zenodo software) | ❌ none | — |
| Results/processed-data archive (Zenodo) | ❌ none | — |
| Preprint | ❌ none (README citation now points to the Zenodo records; no placeholder) | — |
| Paper | ❌ not written | — |

### Sequence when the analysis is final

1. **Lock the analysis** — regenerate `feature_matrix_v1.csv` etc. from the Zenodo raw
   data, finalize the top-20 reordering table and figure, freeze the numbers.
2. **Clean the repo for release** — README structure matches reality (remove the
   nonexistent `src/` modules / XGBoost framing), `environment.yml` reproduces, notebooks
   run top-to-bottom.
3. **Tag the code** — `git tag v0.1 && git push --tags`. Enable the GitHub–Zenodo
   integration first so the tag auto-archives as a **software** record with its own DOI.
4. **Archive results** — deposit processed outputs (`recalibrated_emissions`, final ranking
   table, figures) as a new Zenodo record OR a new version in the existing version group
   (concept 20793130) so raw + code + results share lineage.
5. **Cross-link DOIs** — add the software + results DOIs to README, CITATION.cff, and the
   paper's Data/Code Availability statement; reference the raw-data DOI as the upstream input.
6. **Preprint** — post to EarthArXiv (matches the citation stub) or the target journal's
   preprint server; update the README badge from placeholder to the real link.
7. **Submit** — Brief Communication / Correspondence per the short-paper plan.

> Note: minting a software/results DOI now would lock in numbers we're about to recompute.
> The existing raw-data deposit is the only thing that should be public at this stage.

---

## Technical Gotchas

- ERA5 uses `valid_time` not `time`, variables `ro`/`ssro`/`sro`
- WaW3.0 `plastic_pct` and `mismanaged_pct` are percentages (0-100) in feature matrix; `mpw_kg_cap_day = waste × (plastic/100) × (mismanaged/100)`
- `naturalearth_lowres` deprecated; use naciscdn.org direct download
- `sjoin_nearest` can produce duplicates — deduplicate with `~df.index.duplicated(keep="first")`
- Meijer `dots_exten` = annual midpoint emission (tons/yr)
- Meijer R²=0.71 is on MONTHLY obs (52 points from 16 rivers)
- Numpy arrays from `.values` are read-only; use `.values.copy()` before mutation
- pandas Series needs `.values.reshape(-1,1)` not `.reshape(-1,1)` for sklearn
- ERA5-Land **monthly-averaged** runoff (`ro`) is the mean *daily* accumulation in **m/day**, not m/month: mm/yr = Σ(ro × days_in_month) × 1000. The v1 "30× too low / unit mismatch" was this ×12-instead-of-×365 error, not a problem in the .nc (fixed in V2 3.5)
- Nightlight deviation only applies to rivers with country_iso (93.9% after fixes); missing values filled with 0 (no deviation)

---

## V2 Phase 1 — Observation matching fixed (2026-12-04, branch `v2`)

See `V2_PLAN.md`. Run order: `src/v2/geo.py` (outfall country/admin-1, NE 10m; cached)
→ `scripts/match_observations_by_location.py` → `scripts/v2_phase1_recalibration.py`.
Outputs: `data/processed/v2/observed_flux_{matched,members}_v2.csv`, `results/v2/phase1_*`.

### What was wrong (two bugs, not one)

1. **Value-based matching** (known): v1 matched S3 rows to outfalls by modelled value
   alone → 0/66 in the right country.
2. **Unit error (new)**: v1 treated *every* S3 value as t/month and multiplied the
   47 "annual" rows (Germany, Thailand, Japan) by 12. Once matched by location, those
   rows' modelled values equal Meijer's own outfall values *without* ×12 to 3–4 sig.
   figs (Chao Phraya 4027.0 vs 4027.33, Bangpakong 1335.0 vs 1334.8, Weser 19.0 vs
   19.08, Elbe 41.6 vs 41.66), and each Japanese prefecture value ≈ the sum of that
   prefecture's outfalls (median ratio 1.0; v1 units gave a uniform ~0.09 = 1/12). The
   monthly series are genuinely monthly (Rhone mean×12 = 9.5 vs outfall 9.40). So the
   annual rows are t/yr. `load_s3_table(annual_rows='t/month')` reproduces v1.
   **Confirmed 2026-12-04 against the supplement PDF** (`data/raw/meijer2021/aaz5803_sm.pdf`,
   pp. 16–19): caption "emissions per month or per year in metric tons"; every annual row
   has Period = `year`. All 136 table rows match `src/data/meijer_s3.py` exactly. The PDF
   lists Motagua as a Jan row *plus* a separate "Rio Motagua" May–Oct series (no obs
   bounds) — v1/v2 merge them into one 7-month series; possibly two campaigns.

### Matching (Phase 1.1–1.3)

- `data/reference/s3_observation_sites.csv` (committed): 25 river sites, 39 Japanese
  prefectures (`region`; matched as the *sum* of outfalls in the NE-10m admin-1
  polygon), 2 Can Tho canals (`inland`: ~80 km up the Mekong, no outfall represents
  them → `not_matchable`). Plan said "37 prefectures"; S3 has 39 (37 was v1's count
  after dropping rows).
- River rule: within 25 km and the S3 country, (1) if S3 value is comparable (annual
  rows / complete 12-month series), take the outfall whose Meijer value is within 5 %
  of it — 11 sites, `high`; else (2) largest HydroRIVERS upstream area within 5 km,
  ties between distributary outlets of one reach → largest Meijer value — `medium`.
  `Chao Phraya Nov` reuses the Chao Phraya outfall by design.
- Meijer's outfalls for estuaries lie *inside* the estuary: Elbe at Hamburg, Seine near
  Tancarville. Site coords moved there (documented per row). Saigon was measured in
  HCMC on one branch, ~30 km upstream → snapped to the Saigon–Dong Nai outlet,
  `low` confidence.
- All assertions pass (country, ≤ 25 km, no shared outfall, regions non-empty).
  Confidence: 51 high / 12 medium / 1 low / 2 unmatched. Outfall vs S3 model within
  2× for 54/64; the misses are mostly single-month campaigns (Manila ×6–18).

### Recalibration (Phase 1.4) — `results/v2/phase1_calibration_comparison.csv`

| Scenario | n | slope | R² | LOO RMSE | ΔNL coef (p) | ΔR² | LOO RMSE +NL |
|---|---|---|---|---|---|---|---|
| v1 published (reproduced) | 64 | 0.707 | 0.589 | 0.504 | −0.0080 (0.09) | +0.019 | 0.509 |
| fixed match, v1 units | 64 | 0.439 | 0.442 | 0.589 | −0.0077 (0.03) | +0.043 | 0.596 |
| **v2 (fixed match + units)** | 64 | **0.539** | **0.618** | **0.502** | **+0.0020 (0.51)** | +0.003 | 0.526 |
| v2, predictor = raw Meijer | 64 | 0.638 | 0.586 | 0.521 | −0.0042 (0.20) | +0.011 | 0.550 |
| v2, plastic correction only | 64 | 0.632 | 0.600 | 0.514 | −0.0036 (0.26) | +0.008 | 0.541 |
| v2, no Kuantan | 63 | 0.578 | 0.684 | 0.457 | +0.0021 (0.45) | +0.003 | 0.486 |
| v2, weighted by n_months | 64 | 0.531 | 0.610 | 0.498 | +0.0029 (0.25) | +0.008 | 0.525 |
| v2, no Japan | 25 | 0.532 | 0.640 | 0.729 | +0.0008 (0.89) | 0.000 | 0.784 |

**Decisions**
- **The nightlight term does not survive.** With correct matches its sign flips, it is
  never significant, and it *worsens* LOO RMSE in every variant. Drop ΔNL from the v2
  baseline; v1's "−0.008, ΔR² +0.02" was an artefact of mismatched outfalls.
  `final_ranking_v2.csv` (v1 nb08 export) remains invalid.
- **The overestimation signal survives** (slope < 1 in every variant). Plain S3
  calibration (matching-independent): slope 0.713 → 0.723 with corrected units, but the
  **intercept moves 0.641 → 0.404** — absolute calibrated totals from v1 are too high
  and must be recomputed. Without Japan the plain slope is 0.895 (v1 units: 0.854).
- **High-income 50 %→3 % fix is suspect** (→ Phase 3.1): it hits all 8 EU/US sites and
  leaves them under-predicted (mean log10(obs/E) +0.87 with the fix vs −0.35 without),
  yet overall LOO RMSE is marginally better with it (0.502 vs 0.514). Needs the
  grouped-CV framework before deciding.
- Japan alone has almost no dynamic range (slope 0.24, R² 0.23): the slope is set by
  between-country contrast. Supports modelling Japan as one group (Phase 2.3).

### Monthly coverage (Phase 1.5) — `results/v2/phase1_month_coverage.csv`

`quality_weight = n_months/12` kept per site. 9 single-month sites, 3 two-month.
Kuantan (1 month) is the largest LOO residual (−1.67 dex; obs 12 t/yr vs E ~4,400):
excluding it lifts R² 0.62 → 0.68 — treat as exclude-by-default with sensitivity.
Motagua is 7 months annualised (+1.07 dex residual, under-predicted) — consistent with
missing the rainy-season peak *and* the landfill hypothesis (Phase 4.1).

## V2 Phase 2 — Evaluation framework (2026-12-04)

`src/eval/cv.py` (models: raw, log-log [+dNL], Huber, country random intercept,
Japan-as-one-group weights, n_months weights; schemes: in-sample, LOO, leave-one-
country-out = LOCO; cluster bootstrap by country). Driver: `scripts/v2_phase2_evaluation.py`
→ `results/v2/phase2_{cv_table,bootstrap_coefs,external_checks}.csv`. Data: the 64
location-matched observations (`src/v2/obs_dataset.py`). Predictors: `E_raw` (Meijer),
`E_plastic_only` (× WaW 3.0 plastic ratio), `E_corrected` (nb08: + endorheic + HI fix).

**LOCO is the headline metric** (does the model transfer to an unseen country?).

| Model (n=64) | LOCO RMSE | LOO RMSE | LOCO ρ | LOCO calib. slope |
|---|---|---|---|---|
| raw Meijer (baseline a) | 0.634 | 0.634 | 0.696 | 0.64 |
| log-log on E_raw (baseline b) | 0.537 | 0.521 | 0.664 | 0.89 |
| log-log + dNL on E_corrected (baseline c, v1 model) | 0.569 | 0.526 | 0.666 | 0.90 |
| **log-log on E_plastic_only** | **0.521** | 0.513 | 0.684 | 0.93 |
| log-log on E_corrected | 0.548 | 0.502 | 0.679 | 0.95 |
| Huber / mixed / Japan-one-group (best predictor each) | 0.541 / 0.566 / 0.552 | | | |

Without Kuantan the same ordering holds; best = log-log on `E_plastic_only`, LOCO 0.473.

**Findings / decisions**
- **New baseline to beat in Phase 4: log-log on `E_plastic_only`** (LOCO RMSE 0.521
  all / 0.473 no-Kuantan). WaW 3.0 plastic correction helps out of sample (0.537 → 0.521).
- nb08's extra fixes (endorheic + HI 50→3 %) win LOO but lose LOCO (0.548): they fit
  within-country but don't transfer. Consistent with the Phase 1 HI-fix concern → 3.1.
- dNL makes every model worse under both LOO and LOCO. Dropped.
- Robust (Huber), mixed-model and Japan-down-weighted variants do not beat OLS out of
  sample; mixed-model LOCO calibration slope > 1 (over-shrunk).
- Cluster bootstrap (countries resampled), log-log on E_raw: slope 0.64 [0.44, 0.98],
  P(slope<1) = 0.98; with Japan as one group 0.73 [0.51, 1.09], P = 0.94. The
  overestimation signal survives but its CI touches 1 once Japan is down-weighted.
- External checks (`data/reference/external_checks.csv`, never fitted): Motagua TOC
  "up to 20,000 t/yr" vs raw Meijer 232 and calibrated ~94–110 t/yr → **+2.3 dex**
  gap. Klang 4,234 t/yr vs calibrated ~1,200–2,100 (+0.3–0.5 dex) vs raw Meijer
  12,816 (−0.48). Interceptor catch values are **TODO** (need TOC data) — left blank,
  not guessed.

## V2 Phase 3.1 / 3.3 — Income fix and WaW year coverage (2026-12-04)

Script: `scripts/v2_phase3_data_quality.py` → `results/v2/phase3_{income_cv,waw_year_coverage}.csv`.

### 3.1 The v1 high-income fix has no physical basis — dropped

The `mismanaged_pct == 50` that nb08 "fixes" is **our own placeholder**: notebook 02 sets
`mismanaged = 100 − collection.fillna(50)` when WaW 3.0 has no treatment/collection data
(91 countries, 4,045 outfalls, incl. DEU, FRA, GBR, USA, ITA, ESP, NLD — but also MYS,
NGA, PAK, GHA). Meijer never used this number, so multiplying Meijer's output by 3/50
rescales it by a ratio of our own fill value.

Replaced the hard-coded list with the World Bank FY27 classification
(`data/reference/wb_income_class_FY27.csv`, from CLASS.xlsx; Taiwan added manually as HIC)
and tested every option under the Phase 2 CV framework (log-log on `E_plastic_only`):

| Variant | LOCO RMSE (all / no Kuantan) | LOO RMSE |
|---|---|---|
| **no income adjustment (baseline)** | **0.521 / 0.473** | 0.513 |
| v1 fix, hard-coded list | 0.548 / 0.525 | 0.502 |
| v1 fix, WB FY27 HIC list | 0.548 / 0.525 | 0.502 |
| fitted HIC offset (−0.66 dex, ×0.22) | 0.554 / 0.502 | 0.500 |

The two list versions are identical on the 64 observations. Every income adjustment
improves LOO slightly but **worsens leave-one-country-out**: the offset is identified
almost entirely by Japan (39 of the 49 HIC observations) and does not transfer.
**Decision: v2 uses no income adjustment.** The WB table stays as reference.

### 3.3 WaW 3.0 year coverage

WaW 3.0 reports only the MSW-*generation* year; there is **no year for composition**
(plastic %), so composition vintage cannot be audited from the file. Of 217 countries,
201 report a year; 29 are pre-2018, holding **10.9 % of Meijer's global emission**.
The important ones: **Malaysia (2012; 7.2 % of global emission)** and Viet Nam (2015; 2.8 %).
Malaysia's 24 % plastic fraction — the main driver of its 2× rise in the v1
reordering — rests on 2012 data: treat that headline with caution. 43 countries have
no reported plastic % (filled 12 %), only 2.1 % of emission. All emitting countries
are present in WaW.

### 3.2 Country assignment — NE 10m wired in (2026-12-08)

NE-10m assignment (`src/v2/geo.py`) leaves 2/31,819 outfalls unassigned (v1: 1,944).
`build_outfall_predictors()` now defaults to `countries='ne10m'`: country from geo.py,
WaW 3.0 plastic % re-derived per ISO3 (12 % = no correction when WaW has none), and
nl_deviation computed within the NE-10m country. `countries='v1'` reproduces notebook 08;
the old country is kept as `country_iso_v1`. Script: `scripts/v2_phase3_countries.py` →
`results/v2/phase3_countries_{cv,totals}.csv`.

- 2,423 outfalls change country (1.3 % of Meijer emission). Most had none in v1 (IDN 670,
  PHL 461, PNG 138, IND 133, small island states). **v1 errors fixed:** France was coded `-99`
  by the 110m file (FRA 37 → 317 t/yr); Singapore and Hong Kong did not exist (outfalls went
  to MYS/CHN); Borneo border outfalls MYS→IDN, BRN→MYS (Brunei −79 %); Cabinda/Congo mouth
  AGO→COD.
- **Calibration unchanged:** baseline LOCO RMSE 0.521 under both (Spearman 0.684 → 0.682).
  Only 6/64 observations get a different E (Seine, Rhone, Okinawa, Nagasaki, Niigata,
  Shimane); dNL shifts slightly everywhere.
- **Ranking:** v1's "(none)" bucket (9.6 kt/yr, would rank 12th) disappears, so countries
  12–20 move up one place. Global total +0.07 %.
- Phase 4 results (seasonality, runoff) re-run under the new default: every decision is
  unchanged (runoff upstream LOCO 0.543 vs baseline 0.521).

## V2 Phase 4 — Covariates (in progress, 2026-12-04)

Evaluator: `scripts/v2_phase4_covariates.py <name>` adds one covariate to the baseline
(log-log on `E_plastic_only`) and applies the plan's acceptance tests (LOCO RMSE not
worse, plausible sign, Motagua LOO residual shrinks, Spearman holds, no new |resid|>1
outlier). Results: `results/v2/phase4_<name>_{cv,summary}.csv`.

### 4.2 Flood flashiness — data gap; monthly proxy rejected

The plan assumes ERA5-Land **daily** runoff is in the repo; it is not — only
`era5_land_monthly_runoff_2015_2025.nc` (monthly). Event-scale flashiness (P95/P50)
needs a new daily download (~100 GB via CDS). As a cheap proxy, tested WorldClim
monthly seasonality (`precip_cv`, wettest-month fraction; E-weighted for prefectures):
**rejected** — LOCO RMSE 0.521 → 0.526/0.543, sign unstable across datasets, Motagua
residual unchanged. Monthly climatology is too coarse to capture event-driven
transport; revisit only with daily data.

### 4.1 Landfill pressure — running

`scripts/download_osm_landfills.py` (Overpass, 30° tiles, resumable) →
`scripts/build_landfill_pressure.py` (snap to HydroRIVERS reach ≤1/3/5 km; sum
upstream landfill area in the same MAIN_RIV, decay L = 50/200/1000 km/∞).
Primary covariate fixed a priori: 3 km snap, no decay.

**Source switched 2026-12-08:** overpass-api.de now answers 502 with a notice that
automated/bulk use should self-host; mirrors still broken. New downloader
`scripts/download_overture_landfills.py` reads Overture Maps `base/land_use`
(`class='landfill'`, OSM-derived, ODbL) with DuckDB and writes the same
`landfills_osm.gpkg`. DuckDB does **not** skip data here (landfills are spread over every
row group): each part file is downloaded in full, so the total is **~19 GB** (32 files,
~3.5 min each at 3.4 MB/s). Finished 2026-12-08 on a faster link (~20 MB/s, 13 min):
**58,228 polygons, 9,175 km²** (Overture 2026-11-18.0), incl. Guatemala City "Basurero Zona 3" (0.32 km²).

**Paused 2026-12-04.** First Overpass run used fixed 30° tiles and died on a 502 at tile
(-60,-60) after 4/60 tiles. The downloader now splits failing tiles recursively (down to
1.875°) and resumes from finished tiles (`data/raw/osm/landfill_tiles/`). Expect a few
hundred MB total; run it on a good connection:
`.river-env/bin/python scripts/download_osm_landfills.py` → `scripts/build_landfill_pressure.py`
→ `scripts/v2_phase4_covariates.py landfill`.

## V2 Phase 3.4 — MERIT coverage (2026-12-08)

`scripts/merit_extract_missing_tiles.py` streams only the missing 5° tiles out of the
30° `.tar` archives inside `MERIT_Hydro.zip` (no temp copies): +209 elv (incl. the
corrupt `n10e120`), +165 upa. Every outfall tile is now present (463 elv / 462 slp /
496 upa). Slope for new tiles via `derive_merit_slope_from_elv.py --skip-existing`.
The 0-byte `n00w075_elv.tif` was deleted (no outfall falls in it).

`sample_merit_at_outfalls.py` got an opt-in `--snap-px N` (default 0 = v1 behaviour):
nearest valid pixel for elv/slp, **max** upstream area within N px for upa (snaps onto
the channel instead of a tiny coastal catchment); snap distance written as
`{elv,upa}_snap_px`. (The old `extract_merit.py` used a 50 px radius commented "~5 km";
at 15″ that is ~23 km.) Outputs in `data/processed/v2/`:

| Coverage (31,819 outfalls) | before | exact pixel | snap 4 px (~2 km) |
|---|---|---|---|
| elevation | 29.5 % | 83.8 % | 99.9 % |
| slope | 18.6 % | 57.6 % | 99.8 % |
| upstream area | 43.3 % | 83.8 % | 99.9 % |

Values present before are unchanged (max diff 0).

**MERIT upstream area at the outfall points is not usable as sampled.** Exact pixel: median
0 km², Spearman vs HydroRIVERS `UPLAND_SKM` = 0.01 (outfall coords are not on MERIT's
channel). Snapped 4 px: ρ = 0.36, median log-ratio −0.07 dex, only 49 % within ×2.
→ For upstream area / along-channel work (4.3) use **HydroRIVERS**, already matched to
every outfall (`hydrorivers_at_outfalls.csv`). MERIT stays useful for elevation and slope
(elv snaps are mostly 0 px). MERIT is still not wired into the model (|r| ≤ 0.13, see above).

## V2 Phase 3.5 — ERA5-Land runoff, upstream (2026-12-08)

`scripts/era5_upstream_runoff.py` (~7 min, 3.8 GB RAM) → `data/processed/v2/era5_runoff_outfalls.csv`
(per outfall: `ro_up_mm_yr` 2015–2025 mean, `ro_up_<year>`, `ro_up_cv_interannual`,
`up_area_km2`, `ro_pixel_mm_yr`). Caches in `data/processed/v2/cache/`.

- **Coverage:** the .nc holds 2015-01 → 2026-05; all 12 months present for every year 2015–2025.
- **Units fixed:** values are m/day (see Technical Gotchas). After the fix the median outfall
  runoff is ~1000 mm/yr (v1 reported ~35).
- **Upstream aggregation:** each HydroRIVERS reach gets the runoff at its midpoint (0.1° cell,
  ocean cells filled from the nearest land cell); runoff × `CATCH_SKM` and area are summed down
  `NEXT_DOWN`. 31,792/31,819 outfalls get a value. Accumulated area matches `UPLAND_SKM`
  (basins > 1000 km²: median ratio 1.000, 95th pct 1.001; tiny coastal catchments up to
  +16 % at the 95th pct).
- **Validation vs HydroRIVERS discharge** (`DIS_AV_CMS`/`UPLAND_SKM`, WaterGAP 1971–2000):
  Spearman 0.77, median −0.10 dex, 73 % within ×2. Amazon 989 vs 1097 mm/yr. For large
  rivers the pixel value can be badly wrong (one >2 M km² basin: 1516 mm/yr at the pixel,
  108 upstream, 103 HydroRIVERS). Across all outfalls, pixel and upstream are nearly the same
  because most catchments are tiny.
- **As a Phase 4 covariate** (`v2_phase4_covariates.py runoff`, E-weighted mean, log10):
  **rejected**. LOCO RMSE 0.521 → 0.546 (upstream; 0.543 with NE-10m countries, 3.2) / 0.563 (pixel) / 0.561 (inter-annual CV).
  Spearman drops; upstream adds an Elbe outlier. Meijer's E already contains precipitation,
  so runoff is redundant at n = 64. It stays available as corrected forcing (e.g. for 4.2/5.x),
  not as a calibration term.

## V2 Phase 5.1 — v2 ranking with uncertainty (2026-12-08)

`scripts/v2_phase5_ranking.py` (~20 s) → `data/processed/v2/ranking_v2.csv` (all 31,819
outfalls: estimate, calibration CI, prediction interval, rank + rank interval, ranks and
ratios vs Meijer and v1) and `results/v2/phase5_ranking_{summary,countries,top50,log}`.

Model = Phase 2 decision: log10 F = 0.424 + 0.635 log10(E_plastic_only), n = 64, NE-10m
countries. Cluster-bootstrap slope 95 % [0.42, 0.91]: Meijer overestimates top emitters.

| | Meijer | v1 | v2 |
|---|---|---|---|
| global total (kt/yr) | 1,006 | 890 | **401** [250–826] (median) / ~824 (mean) |
| top-1000 share | 72 % | 51 % | 40 % |
| outfalls for 80 % | 1,659 | 4,407 | 7,080 |

- **Median vs mean total.** The log-log fit predicts the *median* flux. With 0.52 dex
  out-of-country scatter, the mean is ×2.05 (log-normal smearing), so a mean-unbiased total
  is ~824 kt/yr. Most of the gap to Meijer's 1,006 kt is this, not the calibration. Meijer
  and v1 also report medians. **Do not headline "v2 halves global emissions"**; the robust
  claim is the *redistribution* (flatter concentration, Meijer top-20 rivers down 6–23×, median 9×).
- **Countries:** PHL 24 %, IDN 11 %, IND 11 %, MYS 8 %, CHN 7 %. IDN rises 5 → 2 (WaW plastic %
  plus NE-10m assignment), PNG 28 → 12, PAN 21 → 15.
- **Individual river ranks are poorly determined.** The point ranking equals the ranking of
  E_plastic_only (b > 0 is monotone). With iid residuals of 0.52 dex the 95 % rank interval
  of #1 (Pasig/Manila, 2.7 kt/yr, PI 0.2–47 kt) is 1–733. iid is the pessimistic case
  (real errors are spatially correlated), but rankings of single rivers should be
  presented with these intervals, and country/regional aggregates preferred.
- The fit is on observation units (sums of outfalls) and applied per outfall, as in v1.

## V2 Phase 5.2 — 30 Cities view (2026-12-08)

`scripts/v2_phase5_cities.py` (~2 min) → `results/v2/phase5_cities_{announced,candidates,summary,log}`.
City = NE-10m populated place (`data/raw/natural_earth_10m/ne_10m_populated_places`, public
domain). An outfall belongs to a city if it lies within R km, **or** its HydroRIVERS basin
(MAIN_RIV) has a reach within R km, so that inland cities get the river draining them (KL → Klang,
Bangkok → Chao Phraya, LA → LA River). R = 15 km primary, 30 km sensitivity.

**8 announced cities combined, share of global emission:**

| R | Meijer | v1 | v2 |
|---|---|---|---|
| 15 km | 14.8 % | 4.9 % | **4.2 %** |
| 30 km | 17.9 % | 7.3 % | **5.9 %** |

The v1 claim (~20 % Meijer vs ~8 % recalibrated) is **revised to ~15–18 % vs ~4–6 %**. Manila
drives it: 10.1 % of global under Meijer (Pasig = Meijer's #1, 62.6 kt/yr) vs 1.6 % under v2.
Montego Bay and Los Angeles are ≤0.1 % under every model; Panama City 0.3–0.4 %.

**Candidates for the remaining cities** (R = 15 km, by v2 share, distinct top outfall):
Yangon 0.44 %, George Town 0.43 %, Davao 0.36 %, Kochi 0.34 %, Rio de Janeiro 0.34 %,
Kalyan 0.33 % (Mumbai metro, separate outlet), Cagayan de Oro, Bekasi (Jakarta metro),
Chattogram, Recife. Cities Meijer ranks highly but v2 drops: Douala (Meijer city #4 → v2
#41), Patna (#5 → #18, inland on the Ganges, so it inherits the whole basin).

Caveats: shares are fractions of each model's own total (unaffected by the median/mean
factor); the catchment rule credits a city with its whole basin, which over-attributes
for cities on big rivers (Patna, Kolkata); the full candidate list includes overlapping
metros (flagged in `overlaps`).

## V2 Phase 4.1 — Landfill pressure: rejected (2026-12-08)

Data: Overture/OSM, 58,228 landfill polygons (see 4.1 above). `build_landfill_pressure.py`
(~6 min) → `data/processed/v2/landfill_pressure_outfalls.csv`; test
`v2_phase4_covariates.py landfill` → `results/v2/phase4_landfill_{cv,summary,log}`,
build log `results/v2/phase4_landfill_build_log.txt`.

- 2,816 outfalls have upstream landfill (3 km snap); 47/64 observations nonzero.
  Motagua: 8 landfills, 0.43 km² upstream (incl. Guatemala City "Basurero Zona 3", 0.32 km²).
- **Primary (3 km, no decay): rejected.** LOCO RMSE 0.521 → 0.531, **negative coefficient**
  (−0.04), Motagua residual does not shrink (1.105 → 1.123), new Elbe outlier.
- All 12 variants have a negative sign. Short-decay variants (L = 50 km) lower LOCO RMSE
  (to 0.501–0.508) and the Motagua residual (to ~0.97), but with the wrong sign, so they fail
  the a-priori acceptance. Not adopted (and choosing them post hoc would be overfitting).
- Interpretation: the largest upstream landfill areas are in DEU/FRA/NLD/ITA/JPN (Rhine
  104 km², Elbe 97, Seine 21). OSM `landuse=landfill` maps engineered/sanitary sites,
  densest where waste management is good, so it proxies *good* management, not leakage. It
  cannot isolate open dumps like Zona 3. A dumpsite-specific source (e.g. Cottom et al. 2024
  uncollected waste, 4.5) would be needed; an income × landfill interaction was not tried
  (post hoc at n = 64).
- **Phase 4 status:** 4.1 landfill, 4.2 seasonality proxy and runoff (3.5) all rejected. The
  v2 model stays log-log on `E_plastic_only`; 5.1/5.2 outputs stand.

## V2 Phase 5.3 — Motagua case study (2026-12-08)

`notebooks/10_motagua_case_study{,_executed}.ipynb` → `results/v2/phase5_motagua_ladder.png`.

| | t/yr | dex vs observed |
|---|---|---|
| v2, out-of-country fit | 84 | −1.11 |
| v2, all 64 (CI 51–181, PI 7–850) | 89 | −1.08 |
| Meijer 2021 | 232 | −0.66 |
| **observed (S3, 7 months annualised)** | **1,073** | 0 |
| TOC claim "up to" | 20,000 | +1.27 |

- Motagua is **under**-predicted (×12.7 LOO), the opposite of the typical top emitter. The
  calibration (slope < 1) pulls it further down than raw Meijer.
- The TOC claim sits 1.27 dex (×19) above the only observation; nothing here supports it
  as an annual plastic flux.
- Gap closed by tested covariates (LOO residual): best is landfill L = 50 km at 12 %, with the
  wrong sign; runoff pixel 5 %; everything else ≤ 2 % or worse. **No accepted covariate closes the gap.**
- Missing pieces: interceptor catch series (2.4) as a lower bound, and a dumpsite-specific
  covariate (4.5).

## Red-team 1 — Seasonal sampling bias (2026-12-08): objection HOLDS

Objection (user): rainy/dry seasons change plastic flux; if campaigns sampled different
seasons, annualised observations are not comparable. Script `scripts/v2_seasonality_bias_check.py`
→ `results/v2/redteam_seasonality_{obs,fits,log}`.

- 51/64 observations are full-year (immune). 13 are partial-year (1–10 months), annualised as mean × 12.
- S3 supplement (p. 16–17): Meijer's modelled S3 values are scaled to the discharge of the sampled
  month (daily discharge for Seine, Pasig, Meycuayan, Tullahan, "observed during extreme
  conditions"). **Pasig, Tullahan, Meycuayan were sampled in March (Manila dry season)**; Kuantan,
  Pahang and the Chao Phraya single month in November.
- Seasonal factor s = (Meijer modelled, sampled months, × 12) / (Meijer annual at matched outfall):
  Tullahan 0.05, Pasig 0.10, Meycuayan 0.15, Kuantan 0.34, Chao Phraya Nov 0.44, Saigon 0.47 …
  Cengkareng 5.6. s correlates with log E at ρ = −0.84 (the biggest emitters were sampled at low
  flow), so the bias is not random: **it flattens the slope.**
- Like-for-like (obs vs Meijer's own month-matched value): b = 0.73 [0.46, 1.15]; no Japan 0.96.
- Correcting obs by s (k = 1, Meijer's own discharge scaling): **b = 0.79 [0.52, 1.04], P(b<1) = 0.95,
  LOCO RMSE improves 0.521 → 0.509**. Without Japan 0.89 [0.60, 1.12]. Stress tests k = 2/3 push b to
  0.95/1.1 but LOCO worsens (0.62/0.81): the data do not support stronger corrections.
- **Consequence:** the v2 slope 0.635 is partly a dry-season artefact. The overestimation signal
  survives but is weaker (b ≈ 0.8, CI touching 1) and leans on Japan. Proposed: adopt the k = 1
  seasonal correction as the v2 baseline (better LOCO, principled: Meijer's own flow scaling) and
  re-run 5.1/5.2/5.3/figures. Pending user decision.

### Follow-up checks (`scripts/v2_seasonality_checks2.py` → `results/v2/redteam_seasonality2_*`)

| variant | b [95 %] | P(b<1) | LOCO |
|---|---|---|---|
| as used | 0.64 [0.41, 0.90] | 0.99 | 0.521 |
| k=1, Meijer factor | 0.79 [0.52, 1.04] | 0.95 | **0.509** |
| k=1, ERA5 factor | 0.75 [0.39, 1.02] | 0.97 | 0.606 |
| free coef on log s_meijer | 0.77 [0.49, 1.12] | 0.92 | 0.580 |
| drop 13 partial-year | 0.61 [0.28, 2.14] | 0.91 | 0.420* |

\*different (smaller) sample, RMSE not comparable.

- **ERA5 independently confirms the Manila dry-season bias:** Tullahan 0.07 (Meijer 0.05), Pasig
  0.14 (0.10), Meycuayan 0.06 (0.15). These are the observations that drive the top end.
- ERA5 **disagrees** elsewhere: Kuantan Nov 2.49 vs 0.34 (east-coast monsoon peak; Meijer's factor
  says low), Cengkareng 0.90 vs 5.6 (Meijer's factor there is site mismatch, not season), Saigon
  1.29 vs 0.47. Overall ρ = 0.48 (p = 0.10): s_meijer mixes season with site/daily-discharge effects.
- Data-estimated strength: with obs_measured ≈ obs_true × s, the k = 1 correction is c = +1 on log s.
  Fitted c = 0.84 [−0.03, 2.56] for s_meijer: consistent with 1, barely excludes 0. For s_era5 the
  coefficient is unidentified (−0.12 [−3.3, 5.7]).
- **Verdict:** direction robust (P(b<1) ≥ 0.91 in every variant), magnitude not: b ∈ ~0.6–0.8
  depending on how the 13 short campaigns are treated. Report k = 1 (Meijer factor) as primary with
  "as used" and "drop partial-year" as bounds. Not yet adopted downstream.

## Red-team 2 — Attenuation / regression to the mean (2026-12-08): objection HOLDS for the interpretation

Objection: if Meijer's estimates are unbiased but noisy (log E = log T + u), OLS of obs on E has
slope λ = var(log T)/var(log E) < 1 with no structural bias at all. Script
`scripts/v2_redteam_attenuation.py` → `results/v2/redteam_attenuation{.csv,_log.txt}`.

- Meijer's own S3 68 % model band is ±0.57–0.62 dex (all 136 rows). It is derived from obs/model
  scatter, so it includes observation error: an upper bound on model noise. var(log E) over our 64
  observations = 0.91 dex².

| noise su (dex) | slope expected if Meijer unbiased | corrected b (uncorrected obs) | corrected b (seasonal k=1) |
|---|---|---|---|
| 0 | 1.00 | 0.64 [0.42, 0.91], P(b<1) 0.99 | 0.79 [0.52, 1.04], 0.95 |
| 0.2 | 0.96 | 0.66 [0.44, 0.95], 0.99 | 0.83 [0.54, 1.09], 0.90 |
| 0.4 | 0.83 | 0.77 [0.51, 1.10], 0.93 | **0.96 [0.63, 1.26], 0.58** |
| 0.6 | 0.61 | 1.05 [0.70, 1.50], 0.40 | 1.31 [0.86, 1.71], 0.08 |

- With the seasonal correction and a moderate noise level (0.4 dex, below Meijer's own band), the
  slope is consistent with 1: **the data cannot distinguish "Meijer is structurally biased at the top"
  from "Meijer is noisy and the top ranks contain the lucky draws".**
- What still holds: the calibrated prediction E[obs | E] is the right estimate for decisions
  (regression to the mean is real whatever its cause), so "rivers Meijer ranks highest emit, on
  average, several times less than Meijer's number" stands, and so does the flatter ranking.
- What must change: drop "structural overestimation" / "the model overestimates large rivers" as a
  diagnosis. Say: "Meijer's top-ranked values regress toward the mean; consistent with model noise of
  ~0.4 dex; a structural bias cannot be shown with 64 observations."

## Red-team 3 — Japan dominance (2026-12-08): objection PARTLY HOLDS

Script `scripts/v2_redteam_japan.py` → `results/v2/redteam_japan_{jackknife,within,variants,log}`.

| obs | variant | b [95 %] | P(b<1) |
|---|---|---|---|
| seasonal k=1 | all 64 | 0.79 [0.52, 1.04] | 0.95 |
| seasonal k=1 | no Japan (25 obs, 12 countries) | 0.89 [0.61, 1.12] | 0.84 |
| seasonal k=1 | Japan weighted as one | 0.89 [0.64, 1.14] | 0.81 |
| seasonal k=1 | Japan as one aggregate obs | 0.89 [0.62, 1.12] | 0.83 |
| uncorrected | all / no Japan / Japan as one | 0.64 / 0.70 / 0.71 | 0.99 / 0.96 / 0.94 |

- Japan does **not** create the slope through its own trend: its mean residual vs the global line is
  ~0, and dropping it moves b by +0.07 (uncorrected) / +0.10 (corrected). Every other single country
  moves b by ≤ 0.08.
- But Japan's **within-country slope is 0.24** over a narrow range (log E sd 0.42): the observations
  barely track Meijer inside Japan, which is what attenuation (red-team 2) predicts for a narrow range.
  Counted as 39 independent points it adds precision the data do not really have. Treated as one
  source, the corrected slope is ~0.89 with P(b<1) ≈ 0.8.
- The slope is identified by **between-country** spread (13 countries); the high end rests on the
  Philippines (3 single-day March campaigns), Thailand, Malaysia, Indonesia, Viet Nam. After the
  seasonal correction the Philippines sit +0.48 dex above the line and dropping them gives b = 0.71:
  the top end hinges on three dry-season snapshots.
- **Consequence:** report the calibration with Japan as one source (b ≈ 0.89, CI 0.6–1.1) next to
  the all-64 fit; state the effective sample as 13 countries. Combined with red-team 2, the data do
  not establish a slope below 1.

## Red-team 4 — Non-random selection of observed rivers (2026-12-08): objection PARTLY HOLDS

Script `scripts/v2_redteam_selection.py` → `results/v2/redteam_selection_{range,countries,regions,log}`.

- **Range.** Observations span E = 4.5 … 55,000 t/yr (observation units). 21,617 outfalls (68 %) lie
  *below* that range: 2.2 % of Meijer's emission but **13.1 % of v2's**. So 11 of the
  share points v2 moves come from extrapolating the slope below the data. Nothing is above the range
  (the Pasig is both #1 and observed).
- **The redistribution survives inside the observed range:** restricted to in-range outfalls, the top-1000
  share drops 73 % (Meijer) → 46 % (v2). The *ordering* claim is supported; the size of the gain for small
  rivers is an extrapolation.
- **Countries.** The 13 observed countries hold 54 % of Meijer's emission (the Philippines alone 35 %). No
  observations for India (12.6 %), China (7.0 %), Myanmar, Brazil, Bangladesh, Nigeria, Türkiye … By
  region: **South Asia (16 %), Sub-Saharan Africa (6.5 %), Middle East & North Africa: zero observations**;
  East Asia & Pacific has 53 of 64 observations (39 of them Japan).
- LOCO RMSE (0.5 dex) measures transfer to an unseen country, but only among the observed, mostly
  East-Asian/European countries. It says nothing about South Asia or Africa.
- Caveat: observation units are sums of outfalls (prefectures), so the per-outfall range is narrower than
  the observation range. See red-team 5 (scale mismatch).
- **Consequence:** state the domain of validity: emissions-ranked rivers with E ≳ 5 t/yr in observed
  regions. Flag South Asia / Africa estimates and the small-river share as extrapolations. The
  redistribution among large rivers is the supported finding.

## Red-team 5 — Comparability of observations (2026-12-08): no systematic bias; large noise, unequal precision

Script `scripts/v2_redteam_comparability.py` → `results/v2/redteam_comparability_{obs,groups,fits,log}`.
Measurement methods per observation are **not recorded** (neither S3 nor repo), so they are not tested;
precision, campaign type and match quality are.

- **Stated observational precision is poor:** S3 observed low/high bounds give σ_obs median **0.64 dex**
  (×4.4; IQR 0.58–0.82). That is larger than the fit's out-of-country RMSE (0.51–0.52): measurement
  noise, not the model, limits what 64 observations can show.
- **Scatter differs by campaign type:** residual SD 0.35 (annual rows; 47 obs but only JPN/DEU/THA) vs
  0.85 (single-month). Levene p = 0.004 uncorrected → **0.088 after the seasonal correction**: red-team 1's
  correction removes most of the heterogeneity (independent support for it).
- **No systematic offset by campaign type** after correction (−0.19 annual, −0.11 single-month; adding
  offsets worsens LOCO 0.509 → 0.658).
- Inverse-variance weights (τ = 0.4 + stated σ_obs): b = **0.86 [0.56, 1.07]**, P(b<1) 0.91, LOCO 0.497,
  the best LOCO of all variants so far.
- High-confidence matches only: 51 obs but 6 countries; b = 0.67 [0.29, 2.68], uninformative.
- **Consequence:** objection does not reveal a bias, but supports (i) the seasonal correction, (ii)
  inverse-variance weighting as the primary fit, (iii) stating that observational noise (~×4) is the
  binding limit. Unrecorded methods remain an open caveat (would need the original studies).

## Red-team 6 — Median vs mean totals (2026-12-08): objection HOLDS

Script `scripts/v2_redteam_totals.py` → `results/v2/redteam_totals{.csv,_log.txt}`. Meijer total 1,006 kt/yr.

| fit | b | median total | σ=0.25 | σ=0.40 | Duan (residuals) | σ=LOCO RMSE | top-1000 share |
|---|---|---|---|---|---|---|---|
| as used in 5.1 | 0.63 | 401 | 474 | 613 | 777 | 824 | 40 % |
| seasonal k=1 | 0.79 | 489 | 577 | 748 | 832 | 972 | 55 % |
| seasonal, Japan as one | 0.89 | 607 | 717 | 928 | 1,269 | 1,225 | 63 % |
| seasonal, inverse-variance | 0.86 | 524 | 618 | 800 | 909 | 1,008 | 61 % |

(kt/yr; Meijer top-1000 share 72 %.)

- Converted to expected (mean) totals, v2 spans **~470–1,270 kt/yr**, bracketing Meijer's 1,006.
  **"v2 lowers global emission" is not supported**; drop it. The right smearing σ (true scatter, excluding
  observation noise) is not identified because stated obs noise (0.64 dex) ≈ total residual.
- **Concentration shrinks too.** The 5.1 numbers (top-1000 share 72 % → 40 %) used the uncorrected slope.
  With the corrected fits the top-1000 share is **55–63 %**, so the flattening is roughly a third of what 5.1
  reported, and part of that is below-range extrapolation (red-team 4).
- **Consequence:** the 5.1/5.2 headline numbers (401 kt, 40 %, 8 cities 4–6 %) are all from the
  uncorrected fit and must be recomputed with the chosen primary fit before any use.

## V2 primary fit adopted after red-teams (2026-12-08)

`src/v2/primary.py`: seasonally corrected observations (red-team 1) + precision weights
1/(0.4² + σ_obs²) (red-team 5; σ_obs in `data/reference/s3_obs_precision.csv`). Sensitivity: Japan as one
group. Re-run with it: `v2_phase5_ranking.py`, `v2_phase5_cities.py`, `v2_phase4_covariates.py` (all three),
notebooks 10 and 11, README, methods.md. **The 5.1/5.2/5.3 numbers recorded above are superseded:**

| | before (5.1, uncorrected OLS) | primary |
|---|---|---|
| b [95 %] | 0.64 [0.41, 0.90] | **0.86 [0.58, 1.07]**, P(b<1) 0.91 |
| LOCO RMSE | 0.521 | **0.497** |
| global total, median / expected (kt/yr) | 401 / ~824 | **524** [320–1,080] / ~910–1,010 |
| top-1000 share (Meijer 72 %) | 40 % | **61 %** (n80 2,900 vs 1,659) |
| 8 announced cities (Meijer 15–18 %) | 4–6 % | **9.6–12.4 %** (Manila 10.1 → 4.6 %) |
| Meijer top-20 drop | 6–23× | **1.9–4.8× (median 3.3×)** |
| Pasig v2 / rank interval | 2.7 kt, 1–733 | **13.1 kt, 1–146** |
| Motagua obs vs v2 | 1,073 vs 89 (×12) | **826 (corrected) vs 128 (×6.5)** |

- Countries: PHL 26 %, IND 14 %, MYS 11 %, IDN 9 %, CHN 7 %.
- Phase 4 under the primary fit: no covariate accepted (best LOCO: landfill L50, 0.494, negative sign).
  Motagua LOO residual +0.82 dex.
- City candidates (R = 15 km): Kalyan, George Town, Yangon, Bekasi, Jaipur (inland, whole-basin
  attribution), Kochi, Rio de Janeiro, Davao, Kolkata, Cagayan de Oro.

## Red-team 7 — Size-dependent measurement bias (2026-12-08): cannot be ruled out

Script `scripts/v2_redteam_size_bias.py` → `results/v2/redteam_size_bias{.csv,_log.txt}`. Bias model: measured =
true − γ·(log10 E − mean), i.e. the undercount grows γ dex per decade of E, so b_measured = b_true − γ.

- **Tipping point:** γ* = 1 − b = **0.14 dex/decade** [−0.07, 0.42]. Over the observed 4.1 decades of E that is
  an undercount of the largest vs smallest observed river of **×3.8** (CI 1–54); between Meijer's top-20 and
  the median observation **×2.0** (CI 1–7.8). Plausible for surface-only counts (submerged load, estuarine
  retention), so the slope < 1 is **not robust to an untested but plausible bias.**
- **Detectability (weak test):** 25 single-outfall observations, 12 countries. Residuals of the primary fit vs
  log HydroRIVERS discharge at fixed E: partial Spearman 0.04 (p 0.84), slope −0.02 dex per decade of Q. No sign
  of an undercount in high-discharge rivers, but power is low (n = 25, Q is a proxy for depth/submerged
  fraction, some reach matches are dubious, e.g. Thachin Q = 0.16 m³/s).
- **Consequence:** report regression to the mean conditionally ("unless measured fluxes are undercounted
  ×2–4 more in large rivers than small ones"). Measurement method per observation, and weighed interceptor
  catches (which include submerged debris), are the data that would settle it: the core scientific argument
  for the The Ocean Cleanup data request.

## Red-team 8 — What was actually measured? (2026-12-08): Japan is not observational

Sources from Meijer SI Tables S1/S2, methods checked per study → `data/reference/s3_obs_methods.csv`
(column `verified_via` says how; several are from literature knowledge, not re-read). Script
`scripts/v2_redteam_methods.py` → `results/v2/redteam_methods_{fits,groups,log}`.

| method class | n | sources |
|---|---|---|
| model_estimate | 39 | Japan, Nihei et al. 2020 (Water 12:951) |
| surface_visual | 14 | van Emmerik / van Calcar / Vriend / Crosti / Schirinzi |
| collection_surface | 6 | Thai river-mouth barges (partial width), Jones Falls trash wheel |
| multi_compartment | 3 | Ems/Weser/Elbe, Schöneich-Argent 2020 (surface + water column + bed) |
| surface_net | 1 | Rhône, Castro-Jiménez 2019 |
| unknown | 1 | Motagua (Meijer et al. 2020 report not found) |

- **Japan's 39 "observations" are model outputs**: microplastic concentration regressed on urban-area ratio /
  population density (surface 0.335 mm net, 90 sites, mostly low flow) × a MacP/MicP ratio from other
  countries' literature × water-balance discharge, summed over 1 km cells. No macroplastic was measured.
  Model-vs-model; the within-Japan slope 0.24 is the ratio of two models' population sensitivities.
- **Measured only (n = 25, 12 countries): b = 0.90 [0.59, 1.13], P(b<1) 0.80, LOCO RMSE 0.71.** The slope
  barely moves (same as the Japan-as-one sensitivity), but the out-of-country error rises 0.50 → 0.71: the
  primary fit's error was flattered by smooth model estimates. Surface visual/net only: b = 0.89, LOCO 0.82.
- **Size-bias test (red-team 7) is not possible with these data:** every observation of a large river is
  surface-based; the only depth-integrated set (German, n = 3) is small rivers in one country (residual
  −0.2, i.e. not above surface methods, but uninformative). Barges/trash wheel −0.18 (consistent with partial
  catch, n = 6).
- **Consequence:** 64 observations → 25 measurements from 12 countries, essentially all surface-based. Quote the
  error of real measurements (≈0.7 dex, ×5). Candidate change: drop Japan from calibration (or keep it only as
  a model-comparison sensitivity). Depth-integrated or weighed full-catch data from large rivers are the only
  way to test red-team 7.

## Measured-only parallel scenario + ML re-test (2026-12-08)

User decision: keep Japan in the primary fit; run **measured only** (red-team 8) as a parallel scenario.
`src/v2/primary.py::measured_only`; `v2_phase5_ranking.py` adds `v2m_ton_yr`, `v2m_ci_*`, `v2m_pi_*`, `rank_v2m`
and `m_*` summary rows: b = 0.90 [0.59, 1.13], P(b<1) 0.80, LOCO 0.712, total 609 kt [259–1,350], top-1000 64 %.
Ranks identical to primary (monotone transform of one predictor).

**ML re-test** (`scripts/v2_ml_comparison.py` → `results/v2/ml_comparison{.csv,_log.txt}`), LOCO RMSE:

| model | all 64 | measured 25 |
|---|---|---|
| log-log line (primary) | **0.497** | **0.712** |
| quadratic in log E | 0.522 | 0.753 |
| kNN (k = 5) | 0.569 | 0.799 |
| XGBoost, log E | 0.647 | 0.880 |
| XGBoost, log E + area + discharge + dNL | 0.670 | 0.919 (in-sample 0.17: overfit) |
| constant | 1.137 | 1.372 |

Trees also predict a flat constant outside the training range, which covers 68 % of outfalls (all below
E = 4.5 t/yr). Conclusion unchanged from v1: with ≤ 25 independent measurements, the line wins.

## DIRECTION CHANGE → V3 (2026-12-08)

User decision after red-team 8: a recalibration that only re-analyses Meijer's own 25 measurements is too
weak to challenge the model or to justify a data request. New goal: an open, harmonised, method-tagged
database of measured river macroplastic fluxes (incl. post-2020 studies and public interceptor/trap data),
then re-validation of Meijer 2021 and other global models. Plan: `V3_PLAN.md` (phases L1–L5).
The email to The Ocean Cleanup is on hold until L4. Phase L1 (literature search) started.

## V3 L2 started (2026-12-08)

- Schema `src/v3/schema.py`; raw extractions `data/reference/v3/extractions.csv`; build
  `scripts/v3_build_observations.py` → `data/reference/v3/observations.csv` (62 obs, 42 rivers).
- **Rhine trap (Gnann 2026) correction:** the trap caught 0.29 t plastic/yr (4.7 m of 327 m width, 0–0.8 m).
  Surface-flux scaling (visual-count logic) → ~30 t/yr plastic at Cologne, in line with earlier estimates and
  S3 (19–38 t/yr). The headline 446–697 t/yr applies the 0–0.8 m concentration to the whole discharge
  (×1.5 vertical, population-scaled to the sea). So it is NOT direct evidence that surface counts undercount
  ×100 (earlier claim in chat withdrawn). Plastic item mass 24.3 g vs 5.38 g used before is a real ×4.5 issue.
- **Jakarta (Cordova & Nurhati 2019):** full-width 75 m × 1.5 m nets, monthly 13 months, weighed: Dadap 785,
  7 DKI outlets combined 1,300, Bekasi 953 t/yr plastic. Meijer SI visual snapshot of Ciliwung alone = 3,696 t/yr
  (> all 7 DKI outlets): hint that snapshots can also overestimate.
- **Stibora 2026 SI Table S4:** 36 European rivers, harmonised yearly macroplastic mass (log10 kg/yr min–max),
  28 from RIMMEL visual counts. Drini lat/lon swapped in source (corrected).
- Access: Europe PMC full-text API and Frontiers work with curl; Zenodo API (403), Nature (login redirect),
  Elsevier are blocked → manual checklist.

## V3 L2/L3 progress (2026-12-08, later)

- Added: Mekong (van Emmerik 2023; wet nets + dry bridge counts, 4 sites), Odaw (Pinto 2023; Table 2 = period
  means, text = typical values, consistent), Rhine–Meuse 1-year counts (van Emmerik et al. 2022, Earth's
  Future; Rhine at Rotterdam 1.3–56.8 t/yr plastic depending only on item-mass statistics, ×40).
  77 observations, 47 rivers. `campaign_id` added for deduplication (e.g. Stibora's Rhine/Meuse/IJssel = the
  Earth's Future campaign).
- L3: `scripts/v3_match_sites.py` → `data/reference/v3/site_matches.csv` (HydroRIVERS snap, NEXT_DOWN to the
  outlet, Meijer outfall(s), upstream area share; flags sites with a ≥5× larger river within 15 km).
  Decisions in `data/reference/v3/site_match_overrides.csv`: Weser and Jones Falls use v2's high-confidence
  outfalls; Mekong excluded (inland delta, flow reversal: needs a basin-level comparison); small streams
  confirmed. Automatic matches agree with v2's curated matches for 7/9 overlapping rivers.
- First look (not L4): RIMMEL rivers (Stibora-harmonised, n = 28) median obs/Meijer = 0.08, slope 0.16, r = 0.28;
  Odaw 17–150 vs Meijer 1,300 t/yr; Rhine/Meuse/IJssel 3–8× below Meijer. New data mostly lie below Meijer.

## Baltimore Trash Wheels: official data (2026-12-08)

User supplied the Waterfront Partnership of Baltimore `Trash Wheel Collection Data.xlsx` (dumpster log to
Oct 2026, + monthly/daily rainfall, + sampling methodology) and the WPB 2026 Annual Report
(`data/raw/v3/manual/trashwheel/`). Now the source of the Trash Wheel rows (full years: Mister 2015–2025,
Professor 2017–2025, Gwynnda 2022–2025).
- Unit = **US short tons** (report p.28: "383 tons (more than 767,000 pounds)").
- Each sheet ends with an undated grand-total row: excluded (would double the totals).
- Item counts are paddle/bushel sample estimates; **no plastic share by weight** anywhere (dumpster dive
  counts items only). Catches are all litter incl. organic debris → upper bound on plastic, lower bound on
  litter flux (capture efficiency unknown). Other years' annual reports judged unnecessary.
- Jones Falls: 124–282 short t/yr (mean 180) all litter vs Meijer outfall 16.9 t/yr plastic and S3 obs 49.3 t/yr.
- Harris Creek excluded from model comparison: snaps to the same outfall as Jones Falls (30190).


## V3 manual sources + L2/L3 QC (2026-12-08, evening)

Manual checklist done (M1–M7, M9, M10; M8 on hold). Findings per item in `data/reference/v3/manual_findings.csv`.
- **Added:** Clean Currents Coalition (Zenodo 10.5281/zenodo.20736370 v3; 29 river-years, 8 rivers; WET kg of
  device catch = lower bounds, not fluxes), Cordova et al. 2022 Citarum (1.01 ± 0.19 t/day all debris to the
  sea, 86 % plastic), Aisyah 2022 Citarum mouth (items only), Sari 2022 Jakarta booms (one-day inland catches,
  no coordinates), Jakarta outlet coordinates read from Cordova & Nurhati 2019 Fig. 1 (Marunda ambiguous).
  120 observations, 57 rivers.
- **Multi-site matching:** one value for several outlets/devices → sub-sites in `data/reference/v3/multi_sites.csv`;
  Meijer summed over the union of their outfalls; upstream area = per outlet the largest sub-site.
  HydroRIVERS is coarser than Jakarta's canals (7 outlets → 4 Meijer outfalls).
- **Gotcha:** Brewster 2025 Table 1 prints coordinates without minus signs, and three Athi sites (5F, 5G, 5I) as
  D.MMSS (e.g. 1.1436, 36.5347 = 1°14′36″ S, 36°53′47″ E). Fixed in `multi_sites.csv`.
- **L2/L3 QC:** `scripts/v3_qc.py` → `data/reference/v3/observations_qc.csv`: coverage, ERA5 seasonal factor for
  partial-year mass observations (V2 red-team-1 method), plastic_t_yr_ann, mass basis, tier A/B/C, σ_obs
  (reported bounds → interannual SD of multi-year series → tier median; floor 0.1 dex), site type from the
  network, Meijer overlap (same_campaign: Ems, Weser, Mister Trash Wheel; same_river: 13), variant role
  (Gnann: surface flux primary; Stibora's Rhine/Meuse/IJssel = re-harmonisation; Odaw: mouth site D primary).
- Result: 71 observations usable for a model test (50 analysis units, 48 rivers, 11 countries; tier A 34,
  B 37; 29 are capture-device lower bounds). Odaw seasonal factor 0.40 (Mar–May runoff) → ×2.5 annualisation.
- First look (not L4): measured fluxes mostly below Meijer (Citarum 0.36, Jakarta-7 0.23, Bekasi 0.75), but
  Dadap ×5.7 and the Athi cleanup catch alone ×22 above Meijer (Athi includes land-based collection points).

## V3 literature round 2 (2026-12-08, night)

- 33 rows added to `extractions.csv` (153 observations; tiers A 62 / B 47 / C 44; model test 72 obs, 51 units,
  49 rivers, 11 countries).
- **Cimandiri** (Cordova 2023): 300 kg/day plastic -> 114 t/yr after ERA5 seasonal annualisation vs Meijer 323 t/yr
  (ratio 0.35). Net covers ~3 of 138 m without width scaling: flagged lower bound.
- **Belém** (Rosa 2024): excluded via override; 3-12 km2 tidal channels snap to the 49,600 km2 Guamá outlet.
- **Red River** 4TU raw counts (CC0, DOI 10.4121/1ba277d0-...): whole-width items/h from 5-min segment counts,
  40 days May 2021-Apr 2022; mass via de Lange 2023 category masses (mean; lo = median). Nhat Tan 67 t/yr (primary),
  Long Bien 19, Dong Tru 11 (variants: bifurcation branches). Excluded from the model test like the Mekong at
  Phnom Penh (165 km inland, above a multi-mouth delta). Candidate for a future basin-level comparison.
- **Haberstroh 2021** Mekong: same Aug-Sep 2019 campaign as `mekong2023` but ~60x higher mass loads (104 vs 1.7
  t/day upstream). Entered as variants in `v3_qc.VARIANTS`; unreconciled.
- **Kuizenga 2023** Rhine: 21 bridges, items/h only (Table 2 prints lat in the 'Longitude' column).
  Gorinchem and Nijmegen snap to small side channels (`larger_river_nearby`); harmless while items-only.
- Springer (Bago 2025, Romania Danube) returns HTML to curl; Frontiers, IOP, Nature and 4TU download fine.
- **Danube, Romania** (Procop 2024): multipoint nets to 3.6 m, 5 seasonal campaigns 2022-23. Meso-macro (5-100 mm)
  taken as total minus MiPs. Isaccea (primary, 143 km above the outlet) 9.5 t/yr vs Meijer 69 t/yr; flux falls
  downstream (Moldova Veche 48.5 t/yr). Agrees with `stibora2026_danube` (1.8 t/yr) in that Meijer is high.
  Note: the Danube delta is accepted as one HydroRIVERS outlet, whereas Mekong/Red River are excluded.
- **Bago** (Hurley 2025): items/h only (31 / 252 / 200 items/h upstream / city / downstream).
- Totals: 159 observations (A 65 / B 47 / C 47); model test 73 obs, 52 units, 49 rivers, 12 countries.

## V3 L4 first pass: re-validation (2026-12-08, night)

`scripts/v3_revalidate.py` -> `data/reference/v3/revalidation_{units,summary}.csv`. Observations of one analysis
unit are averaged in log10; a unit is censored (Tobit, from below) when all its observations are lower bounds;
intrinsic scatter fitted on top of sigma_obs; unit bootstrap (500) for slope CIs.

| subset | units (censored) | slope [95 % CI] | offset at slope 1 (dex) | median obs/Meijer |
|---|---|---|---|---|
| all (Tobit) | 52 (9) | 1.03 [0.84, 1.26] | -0.70 | 0.12 |
| all, lower bounds dropped | 43 | 0.92 [0.67, 1.15] | -0.90 | 0.11 |
| no Meijer overlap | 42 (9) | 1.03 [0.79, 1.29] | -0.65 | 0.13 |
| surface visual only | 33 | 0.57 [0.12, 0.83] | -1.09 | 0.08 |
| not visual | 19 (9) | 1.13 [0.53, 1.81] | -0.12 | 0.23 |
| Meijer >= 10 t/yr | 29 (9) | 1.31 [0.82, 1.84] | -0.65 | 0.11 |

Reading: on the independent database the dominant signal is a **level offset** (observed ~5-10x below Meijer),
not the V2 slope of ~0.7; a slope < 1 appears only in the surface-visual subset (mostly RIMMEL European rivers,
tiny fluxes). The offset is method-dependent (visual -1.1 dex vs non-visual -0.1 dex), consistent with the
Gnann 2026 Rhine finding that visual counts can be >100x below trap-based totals. Do not over-read yet:
tier A has only 14 units, and surface-visual mass conversions carry large systematic uncertainty.
Next: method-class offsets as nuisance terms, V2 red-teams on V3, and combining with Meijer's 64 S3 rivers.

## V3 L4 second pass: method offsets, campaign influence, V2 + V3 (2026-12-08, night)

`scripts/v3_revalidate2.py` -> `revalidation_{methods,loco,combined}.csv` (Tobit, unit bootstrap 300).

- **Method and river size are confounded.** Median Meijer flux per method class: surface visual 3.8 t/yr (33
  units, mostly RIMMEL European rivers), collection devices 353 t/yr (9, 8 censored), full-width nets 883 t/yr
  (5). With one offset per method and a common slope, the slope falls to 0.49 [0.14, 0.78]; this database cannot
  separate a slope < 1 from method offsets. At slope 1 the offsets are: visual -1.09 [-1.39, -0.84], multi-depth
  -1.03, full-width nets -0.08 [-0.60, 0.76] (Jakarta, Citarum, Cimandiri: about at Meijer level), collection
  devices +0.7 (unconstrained: almost all lower bounds).
- **Leave-one-campaign-out:** slope stable (0.95-1.07). The offset is driven by RIMMEL (28 of 52 units):
  without it the offset at slope 1 is -0.27 dex (~1.9x below Meijer) instead of -0.70.
- **V2 S3 vs V3 with the same Tobit machinery** (V2 sigma assumed 0.3 dex):
  | set | n | slope [95 %] | intercept / offsets |
  |---|---|---|---|
  | V2 S3 | 64 | 0.64 [0.46, 0.82] | +0.47 |
  | V2 S3 without Japan | 25 | 0.72 [0.47, 1.03] | +0.25 |
  | V3 (no Meijer overlap) | 42 (9 cens.) | 1.03 [0.83, 1.28] | -0.68 |
  | V2 S3 + V3 | 106 | 0.79 [0.64, 0.94] | V2 +0.19, V3 -0.34 |
  | V2 S3 without Japan + V3 | 67 | 0.88 [0.73, 1.05] | V2 -0.14, V3 -0.50 |
  The earlier note "without Japan the slope is 0.977" (V2 red-team, different estimator/subset) is **not**
  reproduced here: 0.72 with a CI that reaches 1.
- **Reading so far (superseded by the red-teams below):** the V2 headline (slope ~0.7, top emitters overestimated) holds on Meijer's own S3 rivers
  but is not confirmed by the independent V3 data, whose signal is a method-dependent level offset. The pooled
  slope (0.79-0.88) is between. Large-river observations (nets, booms) sit near Meijer; small European rivers
  measured visually sit ~10x below it. Points towards "validation / evidence map" rather than a recalibrated
  ranking (L4 decision, open).
- Not yet re-run on V3: attenuation, size-cutoff and comparability red-teams.

## V3 L4 red-teams: a mechanistic reading (2026-12-08, night)

`scripts/v3_redteam.py` -> `redteam_{attenuation,paired,covariates,counterfactual,within_groups}.csv`.
Data fix first: the 36 Stibora 2026 rows had no country; `v3_qc.py` now fills it from the matched outfall
(model test: 22 countries, not 12).

1. **Method and region are almost perfectly aligned.** 32 of 33 visual units are European, and 13 of 14
   non-European units are nets, booms or devices. Unit-level covariates cannot separate visual counting, Europe,
   converted mass and compiler-annualised coverage; each one alone takes the offset and pulls the slope down.
2. **Same-river pairs separate the method.** Rhine: visual 8.6 t/yr vs the Gnann surface flux 30 t/yr (-0.55 dex).
   Danube: RIMMEL visual 1.8 vs Procop nets at Isaccea 9.5 t/yr (-0.73 dex). Mean visual undercount -0.64 dex
   at fixed river and region. That is physically expected: visual counts see only floating items >= 2.5 cm in
   daylight, converted with a mean item mass; nets and traps also catch smaller and submerged items. Gnann's
   depth-extrapolated variants (321-558 t/yr) suggest the true gap could be larger.
3. **Every homogeneous subset has a slope < 1 of the size that model noise alone produces.**
   | group | n | sd log E | slope [95 %] | sigma_u implied if Meijer unbiased |
   |---|---|---|---|---|
   | V3 Europe | 38 | 0.82 | 0.51 [0.19, 0.87] | 0.57 dex |
   | V3 surface visual | 33 | 0.92 | 0.57 [0.10, 0.83] | 0.61 dex |
   | V2 S3 | 64 | 0.94 | 0.64 [0.47, 0.82] | 0.57 dex |
   | V2 S3 without Japan | 25 | 1.20 | 0.72 [0.46, 1.02] | 0.63 dex |
   | V3 outside Europe | 14 (9 cens.) | 0.67 | uninformative | - |
   Four independent subsets give the same implied per-river noise, 0.57-0.63 dex, which matches Meijer's own
   S3 68 % band (~0.6 dex). The simplest reading is regression dilution: Meijer's per-river values scatter by
   about a factor 4, and a log-log fit of observations on such a predictor must have a slope of ~0.6-0.75. That
   does not by itself show a structural overestimate of the top emitters (V2 red-team 2 reached the same bound).
   For *prediction* the slope < 1 is still the right correction: it shrinks noisy model values toward the mean.
4. **Why the pooled V3 slope is ~1.** The low-E cluster (small European rivers, visual) sits low because of
   the method undercount (and possibly a Europe-specific Meijer bias); the high-E cluster (tropical nets/booms)
   sits near Meijer. Joining two offset clusters steepens the line. Adding the paired undercount (+0.64 dex)
   back to the visual units gives slope 0.86 and offset -0.32 dex, inside the attenuation range (0.73-0.88 for
   sigma_u 0.4-0.6). So the V2 and V3 slopes are consistent once method and noise are accounted for.
5. **What remains unexplained:** about -0.3 dex (factor 2) below Meijer after the visual correction. Candidates:
   a Europe-specific Meijer overestimate (low mismanaged waste) and retention between land and the measuring
   site. Neither can be separated from the method with the present data.
6. **Data that would break the aliasing:** (a) visual counts with mass in the tropics (Red River 4TU and
   Odaw exist but are excluded or unpaired); (b) nets or traps on European rivers (Danube nets, Rhine trap
   are the only ones); (c) more same-river pairs (Kuizenga items + Rhine trap; Saigon visual + nets).

## V3 tropical search round + method-by-region test (2026-12-08, night)

OpenAlex search (~35 queries) for tropical rivers with mass fluxes; 17 new candidates in `lit_candidates.csv`
(N1-N17). Weighed-mass tropical studies are rare; what exists is mostly surface counts converted to mass.
- Added **Mani et al. 2026** (The Ocean Cleanup / DHI): Ozama 88 t/yr (Meijer 2180), Umgeni 9.1 (380),
  Chao Phraya 708 (4027). Bridge cameras (>= 5 cm, ~50 % of width) x median item mass, model-assisted annual flux.
  Chao Phraya re-snapped to the main-stem outlet (13.6194, 100.5515).
- Added **Schreyers et al. 2024** Saigon, Thu Thiem: net seaward 350-470 kg/day over six tidal cycles (visual x
  item masses weighed at the same site). Outlet shared with the Dong Nai (Saigon = 17 % of upland area); kept via
  override (tidal, 70 km inland).
- Blocked (user downloads): N3 Saigon + Rhine 2026 (MPB), N4 Sabaki/Tana thesis, N5 Jakarta PPE 2021,
  N6 Pulauan, N7 Ganges ES&T 2022, N8 MRC report, N9 yearly-loads 2026.
- Model test now 56 units, 53 rivers, 24 countries. Pooled slope 0.99 [0.84, 1.17].

**Method x region (redteam section 6, slope fixed at 1):** tropical surface counts now exist, so the aliasing is
partly broken. Median residual (uncensored units):
| | capture / weighed | surface count (visual, camera) |
|---|---|---|
| outside Europe | -0.28 (4) | -1.39 (5: Saigon, Odaw, Ozama, Umgeni, Chao Phraya) |
| Europe | -1.05 (6) | -1.07 (32) |
Joint offsets: surface counting -0.72 [-1.33, -0.23]; Europe -0.48 [-1.12, +0.13]; capture methods outside
Europe +0.03 [-0.44, 0.60]. Reading:
1. Surface counting sits ~5x below capture methods in the tropics as well, consistent with the Rhine/Danube
   same-river pairs (-0.55, -0.73). Three independent lines now agree on a method effect of ~0.6-0.7 dex.
   Mechanism: only visible floating items above a size cut-off are counted, and mass is assigned from mean or
   (Mani) median item masses; submerged, small and trapped-in-vegetation plastic is missed.
2. Where tropical rivers are measured with capture methods (Jakarta, Citarum, Cimandiri nets; booms as lower
   bounds) Meijer's level is about right (offset ~0).
3. Europe may carry an additional ~-0.5 dex (CI includes 0). Plausible causes: Meijer's European emissions
   (mismanaged-waste and probability inputs) and retention at weirs/locks; not separable yet. The European
   non-surface cell is small (Rhine trap, Danube nets, Ems/Weser, two 'unknown' Stibora rows).
Caveat: with a free slope the method/region terms still alias with log E (slope collapses to 0.24); the slope-1
reading is preferred because within-group slopes are fully explained by attenuation (section 5).

## V3 user-download round (2026-12-08, late)

Five of seven blocked papers came via the user's downloads (`data/raw/v3/manual/round4/`); Pulauan and the MRC
report could not be found. Added:
- **van Emmerik et al. 2026** (MPB 232:120055): Saigon, Thu Thiem, 2018 nets (151 samples, 88 days, 0-1.3 m):
  net transport 7458 +/- 2255 t/yr (same 2018 data as the Meijer SI Saigon value, re-analysed). Rhine, Nieuwe
  Maas, 2018 nets at 0/2.5/5 m (17 days, Feb-Jun): 58 +/- 22 t/yr. Both assume constant concentration over depth.
- **Cordova et al. 2021** (Chemosphere 268:129360): Cilincing + Marunda outlets, Mar-Apr 2020 nets, 1.68 t/day
  debris for both outlets (1.78 March, 1.58 April; 50-62 % plastic) -> 171 t/yr plastic after seasonal correction
  vs Meijer 1302. **Correction:** first entered as 0.13 t/day, which is the PPE share only (abstract); fixed from
  Sec. 3. Re-run: surface counting -0.74 [-1.15, -0.34], Europe -0.39 [-0.82, 0.01], capture outside Europe
  -0.03 [-0.47, 0.43]; pooled slope 1.02 [0.88, 1.20]; counterfactual slope 0.83, offset -0.26.
- Rejected: Kenya Sabaki/Tana thesis (flux through the net opening only), Ganges ES&T 2022 (land transects).

**Same-river method pairs are now three, one tropical:** Saigon visual (Schreyers 2024) vs nets: -1.12 dex;
Danube -0.73; Rhine -0.62. Mean -0.82 dex. Joint offsets at slope 1: surface counting -0.68 [-1.09, -0.27],
Europe -0.35 [-0.81, +0.05], capture methods outside Europe -0.12 [-0.61, 0.41]. Adding the paired contrast
back to the visual units: slope 0.80, offset -0.29 dex. Model test: 59 units, 54 rivers, 24 countries.
Caveat: the Saigon pair is not simultaneous (nets 2018 full year, visual 3 days May 2022) and the net estimate
extrapolates near-surface concentration over the whole depth, so -1.12 is an upper bound on the method gap there.

## V3 extraction audit (2026-12-08, late)

`scripts/v3_audit_extractions.py` -> `data/reference/v3/audit_extractions.csv`. Every value / bound of the 113
`extractions.csv` rows is searched in the source text (PDF/XML), with number spellings for tables (2.30), scientific
notation (1.7 x 10^3, 1.7 . 10^3) and unit conversions (t->kg, per min->per h). Result: 47 ok, 48 ok (range rows),
5 value derived from verified bounds (midpoints), 10 checked by hand (bounds from +/- SD, subtraction, odd exponents),
3 computed from raw data (Red River). **No value found only in an abstract and no value not found.**
Semantics checked: plastic vs all-litter labels match the sources. Raw-data rows spot-checked (Clean Currents
Citarum 2023 recomputes exactly). Note: Cordova & Nurhati 2019 swap the Dadap/Jakarta item counts between two
sentences (tonnages consistent). Known gap: trash wheel rows are all-litter without a plastic share, so they are
not in the model test.

## V3 database release package (2026-12-08)

Decision (user): option C — publish the database first (Zenodo dataset, CC BY 4.0), keep a method-corrected
ranking as a later, explicitly provisional product. `data/reference/v3/README.md` (data description: files,
columns, tiers, methods, limitations), `sources.csv` (citation, DOI, n, terms per source; Clean Currents CC BY 4.0,
4TU van Thi CC0, article values = cited factual data), `scripts/v3_release.py` (consistency checks, builds
`data/zenodo_v3/river-plastic-flux-observations-v<ver>.zip` + `zenodo_metadata.json`; gitignored). Package =
database CSVs + README + sources + licence + CITATION.cff + MD5SUMS + pipeline scripts; no PDFs, no analysis
outputs. Separate Zenodo record from the V2 raw-input record 10.5281/zenodo.20793131.

## V3 literature round 5: tropical weighed / capture data (2026-12-08)

Goal: more weighed or capture-device fluxes in tropical rivers (needed for the method-corrected ranking).
Result: **no new usable flux.** Read and rejected: Talavera 2024 (Tullahan, upstream items/h), van Emmerik 2020
(Klang crowd counts), Oswald 2026 (Rhine/Meuse items/yr), Dobler 2022 (model), Gutsa 2026 (Umgeni drifters),
Hariyadi 2022 (Citarum pocket net above reservoirs), Meia Ponte 2026 (densities), Pompeu Rosa 2021 UFPA thesis
(Guamá net -339 t/yr: tidal residual of one day per season, sign unstable; lesson: visual tidal residuals in
large estuaries are not emission estimates). MRC Lower Mekong report: DOI exists but the page is still missing.
Operators (The Ocean Cleanup, Sungai Watch, Plastic Fischer, Litterboom/Cape Town) publish only aggregate
totals. Data-request drafts in `docs/v3_data_requests.md` (R1–R5). Database stays v3.0.0 until a batch arrives;
release 3.1.0 for >= 5 new rivers or the first weighed tropical series, 3.0.x for corrections.

## V3 L4 frozen: notebook 12 and figures (2026-12-08)

`notebooks/12_v3_revalidation.ipynb` (+ `_executed`), generated by `scripts/v3_make_notebook12.py`. It checks that
the analysis inputs in `data/reference/v3/` are byte-identical to the Zenodo v3.0.0 package (only the screening
log `lit_candidates.csv` has changed since), re-runs `v3_revalidate.py`, `v3_revalidate2.py`, `v3_redteam.py`, shows
the result tables and writes `results/figures/v3/`:
fig1 observation map by method (multi-site observations drawn at their sub-sites; 6 obs have no coordinates),
fig2 observed vs Meijer by method (lower bounds hollow + arrow, 1:1 and pooled Tobit fit),
fig3 same-river method contrasts (Saigon, Danube, Rhine), fig4 within-group slopes vs attenuation expected from
0.4/0.6 dex noise, fig5 method x region offsets at slope 1. Method colours: categorical slots 1-4 (validated CVD
dE >= 11.8); marker shapes as secondary encoding. Numbers unchanged from the L4 red-team pass.

## V3 side analysis: does the pattern repeat for Lebreton et al. 2017? (2026-12-08)

`scripts/v3_other_models.py` -> `othermodels_units.csv`, `othermodels_summary.csv`. Lebreton 2017 (figshare
10.6084/m9.figshare.4725541, 40,760 mouths; raw in data/raw/lebreton2017, not redistributed: no licence on figshare)
matched to HydroRIVERS outlets by distance + catchment-area agreement (area ratio median 1.00, all within x2), summed
over the same outlet reaches as each unit's Meijer value. 58/59 units (Douro: Lebreton input exactly 0 t/yr).
Mai et al. 2020: no public per-basin data found.

Same units, Tobit, unit bootstrap (slope [95% CI]):
| group | Meijer 2021 | Lebreton 2017 |
|---|---|---|
| all units (58) | 1.01 [0.86, 1.18] | 0.56 [0.40, 0.71] |
| Europe (38) | 0.59 [0.32, 0.93] | 0.36 [0.12, 0.55] |
| surface counting (36) | 0.76 [0.51, 0.96] | 0.49 [0.25, 0.65] |
| outside Europe (20, 9 censored) | 0.02 [-0.44, 0.76] | 0.18 [-0.05, 0.42] |
SD of log E: Meijer 1.26, Lebreton 1.95 dex. Implied per-river noise if each model were unbiased-but-noisy:
Meijer ~0.53-0.66 dex, Lebreton ~1.2-1.3 dex. Models vs each other on these units: r = 0.71, SD of
log10(Lebreton/Meijer) = 1.39 dex, median Lebreton/Meijer 0.18.
Reading: the pattern repeats and is stronger: Lebreton also spreads rivers further apart than the observations do
(slope < 1 in every group, also pooled), consistent with its known concentration of emissions in a few large
rivers. Model-free reading of slope < 1: the model's between-river contrasts exceed the observed ones, so its top
rivers are overstated; the noise reading (sigma_u) additionally assumes errors independent of the true flux.
Method offsets at slope 1 are not identifiable with Lebreton (intervals +-1 dex) because a slope-1 model misfits
badly; the same-river method contrasts (Saigon, Danube, Rhine) do not depend on the model at all.

## V3 literature round 6: the 13 remaining candidates (2026-12-08)

All 13 `to_extract` candidates were resolved; one is left for a manual download.

**Extracted (18 rows, 5 sources, all values found in the source text by `v3_audit_extractions.py`; the one
computed row is in its MANUAL list):**
- `vanderwal2015` (E10, primary DG ENV report found on the JRC site): Rhine ×2 (Rotterdam), Po (Ferrara),
  Danube (Galati); t/yr from the WFW sampler (>5 mm, surface + 0.05 m layer x width x velocity, 5–8 days). Tier C.
  Dalälven was sampled with a manta net only (no mass).
- `pessenlehner2024` (E14): Danube at Hainburg, mean annual load 2009–2014. Total plastic 24.7 t/yr includes
  microplastic (mean 10.0 t/yr), so the macro-comparable row is a computed >5 mm value of 14.7 t/yr (primary). The
  total is a QC variant. Large items were excluded from the mass, so both rows are lower bounds.
- `vanemmerik2023` (E5): Meuse flood vs baseline, items/h (Maastricht, Ravenstein, Moerdijk flood).
- `pinto2024` (A2): Odaw zone means and bridges 6–7, items/h (Dec 2021).
- `pogojeva2023` (new find, listed as E23): Don, Sochi, Matsesta (NE Black Sea), items/h, all litter.

**Closed:** E4 (abstract only; the 2021 data are already in `vanemmerik2022_ef`), E19 (abstract only),
E20 (primary not found; partly covered by `pogojeva2023` and `stibora2026`), A7 (extrapolated stormwater
outlets), A9 (issuu viewer only, no text), S17 (only inside van Calcar 2019), S21 (Korean report),
L5 (Ozama already in `mani2026`).

**M2 van Calcar 2019 (done after a manual download of the supplement):** `vancalcar2019` adds 24 sites in
7 countries, annual-mean items/h from `ERL_14_12_124051_suppdata.xlsx` (sheet Data), stored in
`data/raw/v3/manual/round6/vancalcar2019/`.
- Tiber, Rhone and the 4 Seine sites are compiled from earlier studies, and this is flagged in the notes.
- Kuantan, Pahang and the two Can Tho canals are the same data as Meijer's S3 (`in_meijer_si = y`).
- S17 Klang is covered here.
- The supplement has no coordinates or year, so these rows are items-only, unmatched and outside the model test.
  The analysis numbers below are unchanged.
- The audit now reads `.xlsx` sources (every cell, with rounded spellings).

Totals after van Calcar: 208 observations, 28 sources, 90 rivers, 32 countries.

**Database working copy (not released; v3.0.0 is unchanged on Zenodo):** 184 observations, 27 sources,
80 rivers, 31 countries (v3.0.0: 166 / 22 / 76 / 30). New rivers: Po, Don, Sochi, Matsesta. Model test:
85 observations, 63 units, 55 rivers, 25 countries (v3.0.0: 80 / 59 / 54 / 24).

**Effect on the analysis (working copy vs frozen v3.0.0). The committed analysis CSVs, notebook 12 and the
README still show v3.0.0; regenerate them all at the v3.1.0 release:**

| quantity | v3.0.0 | working copy |
|---|---|---|
| pooled Meijer slope | 1.02 [0.87, 1.20] | 1.00 [0.86, 1.18] |
| offset at slope 1 / scatter | −0.70 / 0.74 | −0.60 / 0.80 |
| within-group slope, Europe | 0.59 | **0.73 [0.43, 1.10]** (unbiased + σu 0.4 would give 0.76) |
| within-group slope, surface counting | 0.71 | 0.71 [0.16, 0.92] |
| method × region: surface counting | −0.74 [−1.15, −0.34] | **−1.00 [−1.51, −0.52]** |
| method × region: Europe | −0.39 [−0.82, 0.01] | −0.17 [−0.68, 0.29] |
| same river, visual minus other: Danube / Rhine / Saigon | −0.73 / −0.62 / −1.12 | **−1.32** / −0.65 / −1.12 |
| leave-one-campaign-out slopes | 0.89–1.05 | 0.76–1.04 (dropping RIMMEL) |
| Lebreton slope, all / Europe | 0.56 / 0.36 | 0.56 / 0.45 |

How to read it:
- **The method effect got stronger and is now clearly separate from region.** The Europe term shrank to
  about zero once European non-visual data (van der Wal nets, Hainburg) were added.
- **The European within-group slope weakened to 0.73,** and its CI includes 1. Key message 3 of the paper
  outline ("slopes 0.5–0.7") must be restated at v3.1.0. Surface counting (0.71, CI below 1) and Lebreton still
  support it.
- **Galati (van der Wal 2015, surface net) is 570 t/yr annualised.** That is ~1.3 dex above Procop's multi-depth
  value at Isaccea, nearly the same place. Non-visual methods disagree with each other too, not only with visual
  counts. Both are tier C/B single campaigns.

**Housekeeping for v3.1.0:**
- The group label 'V3 Europe (32/36 visual)' is hard-coded in `v3_redteam.py:159` and is now stale.
- Notebook 12 asserts that the tables match v3.0.0, so on `main` it will now stop at section 1. To reproduce v3.0.0,
  check out tag `v3.0.0`; at the release, bump the notebook to the v3.1.0 package.

## V3 alternative test 1: within-campaign rank tests (2026-12-09, working copy)

`scripts/v3_rank_tests.py` → `ranktest_pooled.csv`, `ranktest_by_campaign.csv`, `ranktest_units.csv`.
Figure: `results/figures/v3/fig7_rank_tests.png` (`v3_rank_tests_figure.py`).

**Question:** within one campaign (same method, so the method offset cancels), does a model order rivers like
the measurement does?
- Units: distinct model outfalls. Primary observations only, at sites draining at least 50% of the outlet basin.
- van Calcar 2019 (items/h) is linked at river level via the V2 S3 outfall matches (10 rivers, the site nearest
  the mouth).
- Predictors: Meijer, Lebreton, and two naive baselines from HydroRIVERS (basin area and discharge at the outlet).
- Statistics: pair concordance with a bootstrap over outfalls within campaigns, plus a permutation within campaigns.

| set | pairs | Meijer | Lebreton | basin area | discharge |
|---|---|---|---|---|---|
| all 5 campaigns | 439 | 0.59 [0.47, 0.71], p 0.06 | 0.62 | 0.64 | 0.67 |
| without RIMMEL (4 campaigns) | 61 | **0.74 [0.55, 0.91], p 0.01** | 0.69 | 0.39 | 0.44 |

- **Pooled, Meijer does not beat "bigger river, more plastic".** The Meijer − discharge difference is −0.08
  [−0.21, 0.04]. RIMMEL supplies 378 of the 439 pairs. Within its 28 European rivers, Meijer's ρ is 0.19 while
  discharge ρ is 0.61.
- **Without RIMMEL, Meijer beats both baselines.** Meijer − basin area is +0.34 [0.09, 0.60]. The skill sits in
  van Calcar (ρ 0.68 against −0.33 for area): it puts small Asian rivers above large European ones, which basin
  size cannot do.
- **Reading:** Meijer's ranking skill comes from the contrast between regions, driven by the waste data. Within a
  region (the RIMMEL rivers), river size ranks better than the model. This is consistent with the within-group
  slopes being below 1.
- **Caveats:**
  - Few campaigns (5), and the small ones have 3–5 outfalls.
  - Clean Currents devices are lower bounds; ranking them mostly reflects device size.
  - Stibora's count→mass harmonisation: **resolved, not an issue** (see the caveat follow-up below).
- The van Calcar link is approximate: S3 site coordinates, Ciliwung = BKB-Angke canal.

### Caveat follow-up (2026-12-09)

Raw RIMMEL session data: González-Fernández et al. 2021 (Nat. Sustain., 10.1038/s41893-021-00722-6),
Supplementary Data 2. That is 710 sessions with items/h, river width and observed-track width, in
`data/raw/v3/manual/rimmel2021/`. The Stibora 2026 harmonisation is described in a separate Zenodo preprint
(10.5281/zenodo.21890157, which blocks scripts); it is not needed for the results below.

Within RIMMEL (28 rivers), Spearman ρ with the measurement:

| RIMMEL measurement | Meijer | Lebreton | basin area | discharge |
|---|---|---|---|---|
| Stibora mass (main run) | 0.19 | 0.37 | 0.48 | 0.61 |
| raw items/h as reported | 0.17 | 0.40 | 0.49 | 0.60 |
| raw items/h x track width / river width | 0.05 | 0.31 | −0.02 | 0.21 |

- **The Stibora conversion is not the cause.** Ranks on the raw counts are the same as on Stibora's masses.
- **The size baselines' lead within RIMMEL comes from width scaling.** Once the track-to-river-width scaling is
  removed, river size loses its edge.
  - If the reported items/h are scaled to the full river width, part of the baselines' advantage is built into
    the measurement.
  - Either way, **Meijer has no ranking skill among the RIMMEL rivers** (ρ 0.05–0.19).
  - **Resolved (2026-12-09): the reported items/h are full-width fluxes.**
    - In Supplementary Data 3, each river's yearly load (FML, items/yr) equals the session mean of Supplementary
      Data 2 × 8,760 h for all 35 regression rivers (ratio 1.000; Dangaster Binnentief 1.024).
    - That includes rivers observed on a fraction of their width (Vistula width/track 11.3, Guadiana 6.9,
      Llobregat 6.5).
    - The protocol (González-Fernández & Hanke 2017, Front. Mar. Sci. 4:86) records the track width "to allow
      estimation of litter fluxes in relation to the river section total width". Pogojeva 2023 multiplied the Don
      count by 220/70 = 3.
    - The author correction (Nat. Sustain. 2022, 10.1038/s41893-022-01009-0) only concerns misplaced CIs in
      Supplementary Data 3. The copy used here is the updated HTML version.
    - So the "as reported" run is the proper full-river flux, and the main result stands. The per-track run shows
      that river size's lead within RIMMEL rests on the protocol's assumption that litter is spread uniformly
      across the width. That assumption is not an artefact, but it is untested (van Calcar 2019 found transport
      concentrated in part of the width).
    - Meijer has no ranking skill within RIMMEL under either reading.
- **Pooled, every predictor is closer to a coin flip on per-track counts.** Meijer 0.55, Lebreton 0.62,
  basin area 0.48, discharge 0.55; Meijer − discharge = 0.00 [−0.14, 0.14].
- **van Calcar with firm links only** (6 rivers: Chao Phraya, Rhone, Tiber, Rhine, Kuantan, Pahang): Meijer ρ 0.83,
  Lebreton 1.00, basin area 0.37, discharge 0.03. The between-region skill holds.
- **Clean Currents (lower bounds):** results without capture devices are unchanged (Meijer 0.59 vs 0.59).
- **Few campaigns:** unchanged. Only more multi-river campaigns fix this (data requests R1–R6; the 15 extra
  RIMMEL rivers with station coordinates in Supplementary Data 1 could be matched as well).

## V3 alternative test 2: along-river retention (2026-12-09, working copy)

Question: does measured plastic change downstream the way Meijer et al. (2021) assume? Their Eq. 5 gives
P(O) = p_bar ^ D_River. With the best-calibrated parameters (SI Table S15), p_bar is ~0.99 per km for any river
below ~20,000 m3/s, so plastic decays with an e-folding length of **~100 km**. Lebreton 2017 has no retention.

**Method** (`scripts/v3_along_river.py`, figure `v3_along_river_figure.py` → `results/figures/v3/fig8_along_river.png`)
- Pairs: consecutive sites on the same HydroRIVERS flow path, from the same campaign, method and period.
  There are 23 main pairs:
  - Rhine, Kuizenga 2023 (15; one-week snapshot, items/h);
  - Danube, Procop 2024 (2; t/yr);
  - Danube, Pessenlehner 2024 Aschach → Hainburg (1; >5 mm, t/yr);
  - Meuse, van Emmerik 2023 (1 normal-flow pair, 2 July-2021 flood pairs);
  - Bago, Hurley 2025 (2).
- Expected flux at a site: F(s) = Σ over upstream reaches of S_r·exp(−k·distance to s).
  - Source proxy: VIIRS 2021 light × reach catchment area.
  - Sensitivity proxy: light × area × the country's mismanaged-waste rate (RIMMEL S. Data 4).
  - Units cancel in the down/up ratio, so item counts can be used.
- Fit: k is fitted by least squares on the log10 ratios. Confidence intervals come from a bootstrap over pairs (2,000 resamples).
- Excluded:
  - Rhine delta pairs (HydroRIVERS routes the whole Rhine down one distributary).
  - Hard → Konstanz (Lake Constance), reported separately.
  - Odaw: all 4 sites fall on one reach.
  - Red River: sites not matched.
- New data: the Aschach site from Pessenlehner 2024 (Sec. 2.1/3.3) was added to `extractions.csv`.
  - Total 9.4 [6.3–14.3] t/yr, kept as a variant row.
  - The >5 mm value, 5.1 t/yr (computed), is the `upstream_site` row.
  - The model test is unchanged: 85 obs / 63 units.

**Results** (light proxy; the light × MPW proxy gives the same picture)

| subset | pairs | best e-fold (km) | 95% CI | RMS none / Meijer / best (dex) |
|---|---|---|---|---|
| all main pairs | 23 | 12 | 6 – 616 | 0.50 / 0.45 / 0.43 |
| without the Meuse flood | 21 | 176 | 10 – 979 | 0.35 / 0.33 / 0.33 |
| Rhine only | 15 | 138 | 6 – ∞ (15% of bootstraps at k = 0) | 0.33 / 0.32 / 0.32 |
| without the Rhine | 8 | 13 | 4 – 494 | 0.72 / 0.62 / 0.50 |

**Reading**
- Meijer's ~100 km retention is compatible with the data. So is no retention: outside the flood, the two differ by
  0.02 dex in RMS, while neighbouring sites scatter by ~0.3 dex. This test **cannot tell them apart** with the
  current data. It is not evidence for or against the model's river-transport term.
- The short best fit on all pairs (12 km) comes entirely from the July 2021 Meuse flood: Maastricht → Ravenstein
  falls by −1.58 dex (33,000 → 860 items/h). This fits floodplain deposition during an extreme event, which is
  van Emmerik 2023's own interpretation, and is not a steady-state retention rate.
- Single rivers:
  - Danube, Romania: both pairs decline more than no retention predicts.
    - Moldova Veche → Gruia: −0.33 dex, vs Meijer −0.64 (Iron Gates reservoir).
    - Gruia → Isaccea: −0.37 dex, vs Meijer +0.18.
  - Danube, Austria: +0.46 dex, vs Meijer +0.32.
  - Bago: the city site jumps +0.91 dex, vs +0.35 expected, so the urban source is stronger than night light implies.
- Caveats:
  - The source proxy is not Meijer's MPW × P(M) × P(R). This is a test of the retention term only.
  - The Rhine and Meuse values are snapshots.
  - Retention and source placement trade off against each other.
  - More multi-site campaigns with time series (Saigon, Red River with coordinates, Seine) would tighten the CI.

## V3 alternative test 3: simple accuracy metrics (2026-12-09, working copy)

`scripts/v3_accuracy.py` → `data/reference/v3/accuracy_metrics.csv`.

**What is computed**
- The share of analysis units where the prediction is within 2×, 3× or 10× of the measured flux.
- The median absolute error and the mean signed error, both in dex. Error = prediction − measurement.
- Scope: 62 of the 63 model-test units. The Douro (RIMMEL) is dropped because it has Lebreton = 0.
- Confidence intervals: bootstrap over units.
- Predictors compared:
  - Meijer and Lebreton as published;
  - each model after a leave-one-out log-log recalibration (OLS, censoring ignored);
  - two leave-one-out baselines: a fit on upstream area, and a constant (the geometric mean).

| all 62 units | within 2× | within 3× | within 10× [95% CI] | median abs err (dex) | mean err (dex) |
|---|---|---|---|---|---|
| Meijer, raw | 0.16 | 0.24 | 0.55 [0.42, 0.66] | 0.90 | +0.82 |
| Lebreton, raw | 0.19 | 0.26 | 0.50 [0.39, 0.63] | 1.02 | +0.21 |
| Meijer, recalibrated (LOO) | 0.21 | 0.45 | **0.81** [0.71, 0.90] | 0.57 | 0 |
| Lebreton, recalibrated (LOO) | 0.29 | 0.44 | 0.66 [0.55, 0.77] | 0.66 | 0 |
| upstream area (LOO) | 0.11 | 0.18 | 0.45 [0.34, 0.56] | 1.12 | 0 |
| constant (LOO) | 0.11 | 0.15 | 0.47 [0.35, 0.58] | 1.03 | 0 |

**Reading**
- **Raw Meijer** gets about half the rivers within an order of magnitude. On average it overestimates by +0.82 dex,
  a factor of 6.6. Raw it does no better than a constant guess, because the bias swamps the ranking skill.
- **Raw Lebreton** has little bias, +0.21 dex, but more scatter.
- **After recalibration**, Meijer is within 10× for 81% of units and within 3× for 45%. That is clearly better
  than the basin-area and constant baselines. So the information in Meijer is real, but its absolute level is off.
- **Robustness:** the results hold for the 52 uncensored units.
- **By region:**
  - Outside Europe (20 units): the recalibrated Meijer stays at 0.80 within 10×. The area and constant baselines
    fall to 0.25–0.30, so the model's skill is in the contrasts between regions (as in the rank tests).
  - In Europe (42 units): area and constant reach 0.55 within 10×, against 0.81 for recalibrated Meijer.
- **Use in the paper:** this gives a plain-language framing for ESSD and readers, for example "within 10× for X%".
  It complements the slope result.

**Follow-up: leave-one-source-out.** The leave-one-river-out version lets the recalibration learn each campaign's
level from its sister units. That matters here: RIMMEL/Stibora supplies 36 of the 62 units. Holding out all units of
a source at once (all 62 units; within 10×; mean error in dex):

| | within 10× | mean err |
|---|---|---|
| Meijer, recalibrated | 0.44 [0.32, 0.56] | +0.68 |
| Lebreton, recalibrated | 0.31 | +0.79 |
| upstream area | 0.19 | +0.73 |
| constant | 0.18 | +0.70 |

**Reading**
- The headline 0.81 falls to 0.44, below raw Meijer (0.55). The recalibration does not transfer to a campaign it
  has not seen. Most of the gain came from learning each campaign's (method's) level, not the model's.
- Meijer still beats both baselines by a wide margin, so its ranking signal is genuine.
- Outside Europe the result survives (0.75 within 10×). There, no single source dominates.
- To make a recalibration usable for new rivers, the method offset has to be modelled explicitly. This is the case
  for the hierarchical model (method offsets + campaign random effects).

**Follow-up 2: corrections that transfer to unseen sources.** All rows are leave-one-source-out over all 62 units.
The method offset separates mass converted from item counts (visual counting and cameras: Stibora, Mani, Odaw,
Schreyers) from weighed catches.

| correction | within 3× | within 10× [95% CI] | mean err (dex) |
|---|---|---|---|
| Meijer, free slope | 0.19 | 0.44 [0.32, 0.56] | +0.68 |
| Meijer, free slope + method offset | 0.31 | 0.50 | +0.56 |
| Meijer, free slope + method + Europe offsets | 0.29 | 0.48 | +0.61 |
| **Meijer, slope fixed at 1, level only** | 0.39 | **0.74** | — |
| **Meijer, slope fixed at 1 + method offset** | 0.47 | **0.76 [0.66, 0.85]** | −0.08 |
| Lebreton, area or constant, + method offset | 0.10–0.15 | 0.23–0.26 | +1.0 – +1.2 |

**Reading**
- **The free slope is what overfits.** Fitted on all units it is 0.62. Without Stibora it is 0.49, with an
  intercept of +0.79. These coefficients do not carry to a held-out source.
- **What does transfer is a constant level correction** with Meijer's slope kept at 1.
  - Full-data fit: log10(obs) = log10(Meijer) − 0.42 − 0.63·[counts converted to mass].
  - That is Meijer ÷2.6 for weighed catches, and ÷11 for surface counts converted to mass.
  - Held out by source, it gets 74–76% of units within 10× and 47% within 3×, against 55% / 24% raw.
  - It holds in Europe (0.76), outside Europe (0.75) and for uncensored units (0.79).
- **The method offset adds little to the hit rates** (0.74 → 0.76). It removes the remaining bias (mean err −0.08
  vs +0.56) and is needed to interpret the level, but it barely moves the shares.
- **For the paper:** the transferable upgrade is a level (bias) correction, not the slope. The slope below 1 is a
  within-dataset result that does not generalise across campaigns: report it as compression in these data, not as a
  correction to apply to new rivers.
- **Caveats:**
  - The level offset mixes model overestimation with what the observations miss: surface-only sampling, >5 mm, and
    item-to-mass conversion. The −0.63 for converted counts shows the method part is large.
  - Per-source residuals are still large: van der Wal 2015 −1.21, Clean Currents +0.83.
  - Only 14 sources, and Stibora is 35 of the 62 units.

## V3 literature round 7: user downloads of blocked sources (2026-12-09, working copy)

Files are in `data/raw/v3/manual/round7/` (gitignored).

- **N6 Pulauan** (Requiron & Bacosa 2022, Philipp. J. Sci. 151:1211) → `requiron2022_pulauan`.
  - Visual counts at Pulauan Bridge (~300 m from the mouth, 60 m wide), 2 × 1 h per day, 2–11 Jul 2021.
  - 1,636 items in 20 h = 81.8 items/h (computed; morning 128, afternoon 36).
  - Tidal: both flow directions counted.
  - Items only.
  - Site: Pulauan Bridge at 8.634792, 123.413846, as identified by the user.
  - Matched to the outlet reach: snap 1.2 km, upland area 408 km² vs the paper's 390 km² area. Meijer gives
    219 t/yr there.
  - It stays out of the model test because the values are items only.
- **N8 MRC 2022** (Lower Mekong riverine plastic report, doi 10.52107/mrc.aqrsb2) → `mrc2022_cantho`.
  - Value: Can Tho (Hau/Bassac) 2.16 t/day of plastic, read from the Fig. 5.3 image (tier C, `figure_read`).
  - Method: a net 8 m wide, 1 dry-season week (Mar–Apr 2020), scaled by an "estimated river width and depth"
    that is not documented.
  - This is a secondary synthesis of UNEP CounterMEASURE II. The other sites are pieces/m²/h of net area only.
  - **Excluded from the model test** (override `exclude`): it lies inside the multi-mouth Mekong delta, and
    HydroRIVERS routes the whole Mekong down one distributary (774,000 km²). Same policy as the Phnom Penh rows.
  - The ERA5 dry-season factor would also have multiplied it by 7.4 (to 5,800 t/yr).
- **S21 Nakdong**: the source is Shin & Park 2020, a one-page Korean conference abstract (K-water / Konkuk
  University). It has no numbers, and OpenAlex finds no follow-up paper. Status changed to `data_request` (K-water).
  - The user also downloaded Eo et al. 2019 (Nakdong *microplastic* annual load, 53 t/yr, >20 µm) and Kim & Kim
    2023 (estuary geomorphology). Neither is a macroplastic flux; neither was added.
- **A9 Tanzania** → `eco2024_feza`.
  - Source: Eco / The Recycler River Trap report, August 2024 (issuu). Read from the user's screenshots, saved in
    `round7/a9/`.
  - Feza River, Dar es Salaam: a floating barrier caught 145 kg of waste in August 2024.
  - Plastic = PET 49 + hard plastics 8 + styrofoam 5 + sachets 1 = 63 kg, i.e. 2.03 kg/day (0.74 t/yr).
    Fabric and shoes are excluded.
  - Lower bound (capture device).
  - Site -6.859454, 39.299866, as identified by the user (plus code 47RX+8WX).
  - Excluded from the model test by override. The photos show a narrow concrete channel, below HydroRIVERS
    resolution. The nearest reach (0.86 km) is the outlet of a ~950 km² system: Meijer 645 t/yr, and ERA5 would
    have annualised the August catch ×6.9.
- Totals: 213 observations, 31 sources, 93 rivers, 34 countries. The model test is unchanged (85 obs / 63 units).

## V3 Zenodo round (2026-12-09, user downloads; working copy)

Zenodo blocks scripted access (HTTP 403, including the search API), so the user searches and downloads; Claude reviews.
Files are in `data/raw/v3/manual/zenodo/` (gitignored). Candidates are logged as Z1–Z12 in `lit_candidates.csv`.

**Added: `jia2025`, Saigon** (Z6).
- Sources: the dataset is 10.5281/zenodo.17387612 (5 GB of images, not downloaded). The values come from the
  open-access article (Jia et al. 2026, Water Res. 289:124833, KITopen copy).
- Method: human counts on time-lapse images, 5 points × 7 m per bridge, scaled to the river width.
- Values: Thu Thiem 2,885 items/h (9 Sep 2023); Binh Loi 3,340 items/h (12 Sep 2023, value read from Fig. 11).
- Ebb tide only; litter; items only.
- Binh Loi has no coordinates. Neither row is in the model test (items).
- The article's detector results (858 and 826 items/h, 3–4× below the human counts) are kept in the notes.

**Rejected:**
- Conference abstracts: MICRO 2022/2024 abstracts and the CLAIM policy brief.
- Image-detection sets: the GoPro labels/images and the Amsterdam Oostpoort camera set.
- Marine surveys: DOORS Black Sea cruise, Savva Levantine, HCMR Aegean micro-litter, and the PLP2021 remote-sensing set.

**Leads:**
- CLAIM Kifissos boom catch logs.
- Kiessling 2021 Plastic Pirates: items per metre of width per hour at ~164 German rivers. It could become an
  items-only extension, but it is not a cross-section flux.

Totals: 215 observations. The model test is unchanged (85 obs / 63 units).

## V3 DataCite search + Motagua (2026-12-09, working copy)

**DataCite as a way around blocked repositories.** DataCite indexes Zenodo, 4TU, figshare, DANS, Dataverse and
NERC records, and api.datacite.org is not blocked. 38 queries returned 470 dataset records, about a dozen of them
new and relevant. File downloads from figshare (403), Harvard Dataverse (no file list) and Zenodo are still
blocked, so the user downloads; the priority list is in the session log.

**Motagua, Guatemala** → `meijer2020motagua`.
- Source: figshare 10.6084/m9.figshare.13370954, CC BY 4.0. Data for the preprint "Plastics of the Caribbean"
  (Meijer, van Emmerik, Loozen & Mazariegos-Ortiz 2020).
- Method: visual counts over the full width at Morales in 2019 (also Las Vacas and Zacapa). Monthly t/month =
  mean items/h × hours × 5 g/item × 1.5 (water-column factor).
- **This is the source of the Meijer 2021 SI S3 Motagua calibration value.** The S3 method had been "report not
  found" since V2. Sum of the 7 monthly totals (Jan + May–Oct) × 12/7 = 1,073.1 t/yr, which reproduces S3
  (1,072.97). So that calibration point is a visual count converted with a global mean item mass.
- The January row is inconsistent: 0 items/h is listed with 5.29 million items/month and 39.7 t.
- Rows:
  - Primary: the May–Oct mean, 3.186 t/day. ERA5-annualised (factor 1.25) to 934 t/yr.
  - Variant: Meijer's annualisation, 1,073 t/yr.
- Site: approximate Morales bridge coordinates. Matched to the Motagua main stem: 14,803 km², 91 % of the outlet
  area, 88 km inland.
- Model comparison: Meijer outfall 232 t/yr, so observed / Meijer ≈ 4. `meijer_overlap = same_campaign`.
- Totals: 217 observations; model test 86 obs / 64 units.

**DataCite follow-up: user downloads (items 3, 4, 6, 7)**

None of these adds a new observation. They are logged as D2–D5 in `lit_candidates.csv`.

- **D2 Stibora et al. 2026, "Harmonizing riverine micro- and macroplastic transport measurements"** (Zenodo).
  - This is **not a competing database.** It is the same 36 European rivers as `stibora2026`, harmonised to
    kg/yr *ranges* using item-mass bounds (0.53–6.3 g) and a surface-to-full-depth factor.
  - Only new value: the Po mouth, 33.2 items/h (ISPRA Quaderno 19/2024). This is a lead for E17.
  - **Must be cited and contrasted in the paper.** Their approach gives ranges per river; ours gives
    observation-level QC, tiers and model matching.
- **D3 "Three Rivers to the Test"** (figshare): daily camera series from the same campaign as `mani2026`.
  - Ozama ~121 t/yr (vs 88 in `mani2026`); Umgeni 9.5 (vs 9.1).
  - Chao Phraya: net upstream at km 55 over 175 tidal days.
  - Useful as a cross-check of `mani2026`; no new rows.
- **D4 KRAKE trap, Cologne**: the raw data behind `gnann2026`. Consistent with it.
- **D5 Tuul, Mongolia**: single 5-min bridge videos with 1–8 items each. The Tuul drains to Lake Baikal, so there
  is no ocean outlet. Rejected.

**PENDING (major): D6 Portoviejo, Ecuador.** Weighed barrier catches, 2021–22. Harvard Dataverse and NERC EIDC both
fail, for scripts and so far for the user. Retry by hand or contact the authors (Exeter). D7 Louhajang (Bangladesh)
is pending for the same reason.

**Portoviejo, Ecuador (D6 → `pinheiro2025`)** and **Louhajang, Bangladesh (D7)**

How the files were found:
- Both Harvard Dataverse records are deaccessioned.
- Portoviejo moved to NERC EIDC (OGL licence); Claude Desktop downloaded it to `data/raw/v3/portoviejo/`.
- The paper (Pinheiro et al. 2025, J. Ind. Ecol., open access) comes from the Europe PMC full-text XML
  (`portoviejo/paper/epmc.xml`). The PMC HTML page serves a JavaScript challenge.

The data:
- Weekly weighed catches by OSPAR category from the Azure floating barrier, 2021–22, at Portoviejo city.
- 13.9 t in all, 87 % of it filled bags of household waste (direct dumping).

The paper's plastic figure is not reproducible:
- The paper reports 6.2 t of plastic over 2 years: 5.1 t of OSPAR plastic items plus 1.09 t from the bags
  (9 % household plastic share).
- In the EIDC data the plastic categories sum to only **911 kg** over 2021–22.
- The paper also labels the yearly *total litter* (5.7, 8.1 t) as plastic.

Rows:
- Primary: `pinheiro2025_portoviejo_2022` = 2022 plastic categories 554 kg + 9 % × filled bags 7,209 kg
  = **1.20 t/yr**. Flagged lower bound (`capture_device_lower_bound=y`): the barrier is removed at stage
  > 4.5 m (Mar–Apr), there is no weekend collection, and the barrier's share of the width is not reported.
- Variant: the paper's 3.1 t/yr.

Match and model comparison:
- Snap 3.7 km; 1,236 km² upstream (60 % of the basin; Poza Honda dam upstream); 26 km from the mouth,
  where the paper says ~25.
- Meijer 70.6 t/yr, so observed / Meijer ≈ 0.017 (−1.77 dex). Even the paper's own value is 23× below
  Meijer.
- This is the first South American river in the test; the paper notes that Meijer has none in its
  calibration.

Louhajang (D7) is rejected: the deposit never had files. The abstract gives 7.58 kg and 515 items in total.
Summary in `data/raw/v3/louhajang/README.md`.

Totals: 219 observations; model test 87 obs / 65 units.

## V3 U3 Tobit with item units: TO REVIEW (2026-12-12)

`scripts/v3_U3_tobit.py` -> `results/v3_U3_tobit.md`. Adding the 19 item-derived units (B v2 + C1 + E) moves the
pooled Meijer 2021 slope from 1.03 [0.89, 1.19] (n = 66) to 0.94 [0.80, 1.09] (n = 85). The fit line is then no
longer near-parallel to the 1:1 line (slope 1 = Meijer scales correctly from small to large rivers, only a constant
offset). The shift is inside both CIs, so it is not a significant break, but it needs checking before it is used:

- Are the item units biased with river size? Item counts come mostly from large Asian rivers; a constant 17.1 g/item
  and a constant x1.33 may under-convert large rivers (bigger items, more submerged load) and flatten the slope.
- Item-only OLS slope is 0.69 (n = 19): check which units pull it (Pacific: Citarum, Saigon, Ciliwung).
- Repeat with B2 (10.8 g for high-income countries) and C0 (no ERA5 factor) to see whether the flattening survives.
- Status: kept as a sensitivity, NOT the primary result. Primary stays the 66-unit fit.

### Review result (2026-12-12, `scripts/v3_U3_tobit_review.py` -> `results/v3_U3_tobit_review.md`)

- Robust to the conversion choices: the shift is -0.09 in every scenario (primary, B2, C0, E off).
- Not driven by one river: dropping any single item unit moves the slope by at most +0.017 (Citarum, Kuantan).
- It is a property of the item class: items-only slope 0.46-0.53, and item residuals against the 66-unit fit fall
  about 0.19 dex per decade of Meijer flux faster than the main units' own residuals.
- Reading: item-derived fluxes are increasingly low for larger rivers. Most likely the conversion (fixed g/item,
  fixed visibility factor, surface counts missing submerged load in big rivers), not Meijer. Keep the 66-unit fit as
  primary; report the with-items fit as a sensitivity with this caveat. Possible fix to test later: a size-dependent
  conversion (e.g. item mass or visibility factor as a function of discharge) calibrated on rivers with both items and
  weighed mass.
- Workstream S (12-12): item mass vs discharge gamma -0.02±0.10 dex/decade, B1 stays; U3 85-unit size trend not explained by item mass or depth correction; see docs/v3_conversion/workstreamS/S_final_rule.md

### Workstream W (2026-12-12): does step C flatten the U3 slope?

Prereg `docs/v3_conversion/workstreamW/W_preregistration.md`, result `W_final_report.md`, script
`scripts/v3_W_width_annualisation.py` (blind / unblind stages), `results/v3_W_width_annualisation.md`.
- Width extrapolation is not the cause: Kuizenga/van Emmerik 2023/Jia scale by R/O; only van Calcar 2019 sums sections
  without a track width, and even a 15 m track worst case moves the 85-unit slope by +0.014.
- Annualisation explains part: C3 (design-bias correction, k=0) takes the item excess trend -0.19 -> -0.11 dex/decade
  and the 85-unit slope 0.936 -> 0.968; combined with the width worst case 0.981 (excess -0.075). Not promoted: the
  width rule needs source evidence and C3 alone misses the frozen thresholds. 66-unit fit stays primary.
- C1 leaves item units ~0.25 dex low on average (single-day campaigns); C3 for item rows is a pending decision.
- 2026-12-12 (Pablo): **C3 adopted for item rows** (declared deviation, justified by C's blind validation).
  `V3_C_ITEMS=C3` -> combined_U3_*_v2_C3.csv, results/v3_U3_tobit_C3.md. 85-unit slope 0.968 [0.84, 1.12]; item offset
  vs weighed -0.26 -> -0.01 dex; Pacific with items 0.56 [0.02, 1.43]. Frozen W thresholds still missed by ~0.01
  (shift -0.060, excess -0.107): 66-unit fit stays primary, 85-unit is the main sensitivity.
  v3_U3_tobit.py now falls back to river_outfalls.csv (row index = outfall_idx) when ranking_v2.csv is absent.

## V3 re-run of revalidation / red-team / other models on the primary units (2026-12-19)

- The committed uncorrected outputs already had the 66 units (re-run 2026-12-10, `4e1cc52`); re-running
  `v3_revalidate`, `v3_revalidate2`, `v3_other_models` reproduces them byte-identical. New: the same four scripts with
  `V3_VISIBILITY=E0_mass_v2` (the unit definition of the primary fit) -> `*_vis_E0_mass_v2.csv` in data/reference/v3
  and results/map. Pooled Tobit 0.993 [0.85, 1.15], n = 66, 12 censored (matches v3_visibility_comparison);
  common-slope method model 0.72; Lebreton 2017 slope 0.56. The 85-unit items set (C3) stays in `v3_U3_tobit.py`;
  these scripts build units from observations_qc and do not include item-derived units.
- Red-team covariate fixes (`v3_redteam.unit_covariates`): only model_test rows enter a unit's covariates (Isaccea was
  averaged with Procop's Gruia / Moldova Veche: 736 -> 143 km, frac 0.80 -> 0.99; Hainburg 2154 -> 2010 km); Weser
  (Bremerhaven, past the end of the HydroRIVERS main stem) set to frac 1, 0 km. Distance to mouth: +0.22 -> +0.48 per
  100 km [0.24, 1.54]; log upstream fraction -0.65 -> -1.65 [-18.7, -0.36] (bootstrap unstable: Lat Phrao frac 0.001).
- Paired visual-vs-other contrast: the "same reach" filter was a name filter (Gruia, Moldova Veche) and let the round-6
  Pessenlehner Hainburg / Aschach rows (2,000+ km up the Danube) in; now sites > 500 km from the mouth are dropped.
  Saigon -1.12, Danube -1.62 (Isaccea 9.5 and van der Wal Galati 570 t/yr disagree by 60x), Rhine -0.65; mean
  **-1.13 dex** (the -0.82 of 2026-12-08 had only Isaccea on the Danube). Counterfactual slope 0.76 (0.74 with E0_mass_v2),
  offset ~0. The "~10x" wording is replaced by the range 4-40x (0.6-1.6 dex) in the map export and brief.
- Map export notes: censored non-device units no longer say "device catch"; other-sites layer distinguishes variants
  of a shown unit from secondary estimates with no unit (Haberstroh 2021 Mekong) and adds the harmonised
  `plastic_t_yr` next to the raw `value`; Rhine note 3-5x -> 3-7x.

### 2026-12-28: Hagenbeek 2026 (Chao Phraya) added

4 item-count rows (4 Bangkok bridges, 2025); 223 observations, 35 sources. Primary test unchanged (66 units). Item set 86 units:
slope 0.968 -> 0.975 [0.84, 1.11], Pacific 0.563 -> 0.588 [0.02, 1.53]. Stays a sensitivity (shift -0.053 vs 0.05).
Decisions, sensitivities and the item-mass refit: `docs/v3_conversion/R4_hagenbeek2026_addendum.md`. The paper draft is updated;
the Zenodo release (v3.1.0) still describes the 219-observation database.

### 2026-12-29: ISPRA 2024 (12 Italian rivers) added

12 item-count rows (visual counts, June 2022 - May 2023); 235 observations, 36 sources, 103 rivers. Primary test unchanged (66
units). Tiber (Fiumicino canal) and Po (delta) excluded by existing rules. Item set 96 units: slope 0.975 -> 0.978 [0.86, 1.09].
Stays a sensitivity: slope shift -0.0502 vs the 0.05 limit, not moved. Decisions and sensitivities:
`docs/v3_conversion/R5_ispra2024_addendum.md`. The paper draft text is updated; figures and maps are not regenerated; the
Zenodo release (v3.1.0) still describes the 219-observation database.

### 2026-12-30: R6, Tiber, Aarhus, Odaw full year and delta basins

4 item-count rows; 239 observations, 39 sources, 104 rivers. Primary test unchanged (66 units, 1.028). Item set 96 -> 98 units:
slope 0.978 -> 0.958 [0.86, 1.08]; with the three delta units (101) 0.965 [0.86, 1.09]. Shift vs the 66 units -0.071 / -0.063,
further outside the 0.05 limit, so it stays a sensitivity. Decisions, results and caveats:
`docs/v3_conversion/R6_new_rivers_deltas_addendum.md`; `scripts/v3_R6_deltas.py`, `results/v3_R6_deltas.md`.
Built in the cloud without the gitignored inputs (trash wheels, HydroRIVERS, ERA5): the values of existing rows that need them were
reused, and the Aarhus HydroRIVERS attributes were blank. Rerun the same day on the laptop with the full data (97549cc):
every fit reproduced, the Aarhus attributes are now filled.
The paper draft text is updated; figures, maps and Zenodo are not.
