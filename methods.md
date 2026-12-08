# Methods (v2)

What the code in this repository actually does. The development log with every decision,
negative result and number is in `DEV_NOTES.md`; the work plan in `V2_PLAN.md`.

This is a **recalibration** of the published Meijer et al. (2021) outfall emissions against
observations, plus input-data corrections. It is not a machine-learning model: with 64
calibration points, XGBoost did not beat a linear calibration (v1, R² < 0) and was dropped.

---

## 1. Starting point: Meijer 2021 outfall emissions

`E_raw` = Meijer's modelled midpoint emission (t/yr) at each of 31,819 river outfalls
(`dots_exten` in the published shapefile). Meijer's model is
mismanaged plastic waste × mobilisation probability × river-transport probability, with a
constant 12 % plastic fraction of mismanaged waste. We do not re-run that model; we correct
and calibrate its output.

## 2. Input corrections

- **Country assignment** (`src/v2/geo.py`): each outfall gets a country (ISO3) and admin-1
  unit from Natural Earth 10m, point-in-polygon first, else nearest polygon within 50 km
  (great-circle). 2 of 31,819 outfalls stay unassigned (v1, 110m: 1,944).
- **Plastic fraction** (`src/v2/nb08_pipeline.py`): Meijer's constant 12 % is replaced by the
  country's plastic share of MSW from World Bank What a Waste 3.0:
  `E_plastic_only = E_raw × plastic_pct / 12` (no change where WaW reports no plastic share).
- **Dropped v1 fixes:** the high-income "50 % → 3 % mismanaged" rescale (it rescaled by our own
  fill value; it worsened leave-one-country-out error) and the within-country nightlight term
  (worse under every CV scheme). Endorheic zeroing is not applied to `E_plastic_only`.

## 3. Observations

64 annual fluxes from Meijer 2021 Table S3, matched **by location** to outfalls
(`scripts/match_observations_by_location.py`; sites in `data/reference/s3_observation_sites.csv`):
25 river sites (one or more outfalls) and 39 Japanese prefectures (sum of the prefecture's
outfalls, NE-10m admin-1). Monthly series are annualised (mean × 12); rows that S3 reports per
year are used as t/yr. v1 matched by modelled value and treated annual rows as monthly; both
bugs are fixed (DEV_NOTES "V2 Phase 1").

## 4. Calibration model

`log10(F_obs) = a + b · log10(E_plastic_only)`, ordinary least squares on the 64 observations
(`src/eval/cv.py`, `LogLog`). Current fit: a = 0.424, b = 0.635.

Model selection used **leave-one-country-out (LOCO)** cross-validation as the headline metric
(does the calibration transfer to an unseen country?), plus LOO and a country-cluster
bootstrap. Baseline LOCO RMSE = 0.521 dex (Spearman 0.68). Alternatives tested and not
adopted: raw Meijer, log-log on E_raw, Huber, country random intercept, Japan down-weighting,
income adjustments.

**Covariate tests** (`scripts/v2_phase4_covariates.py`): a covariate is accepted only if LOCO
RMSE does not get worse, Spearman holds, the sign is physically plausible, the Motagua residual
shrinks and no new |residual| > 1 dex outlier appears. Tested and rejected: upstream OSM
landfill area (Overture Maps), monthly precipitation seasonality, ERA5-Land runoff (upstream
area-weighted, 2015–2025). MERIT slope/elevation were only screened (|r| ≤ 0.13 with the calibration ratio) and not wired in.

## 5. Ranking and uncertainty

`scripts/v2_phase5_ranking.py` → `data/processed/v2/ranking_v2.csv`:

- estimate `10^(a + b log10 E_plastic_only)` per outfall (a median estimate);
- 95 % **calibration CI** from 2,000 country-cluster bootstrap fits of (a, b);
- 95 % **prediction interval** for one river: bootstrap (a, b) + residual N(0, 0.521 dex);
- 95 % **rank interval** from 1,000 Monte Carlo draws of the same (independent residuals,
  a pessimistic assumption);
- ranks and ratios vs Meijer 2021 and v1.

Totals are sums of median estimates, as in Meijer. With 0.52 dex scatter the mean is ×2.05
higher; global totals should be quoted with that caveat (v2: 401 kt/yr median, ~824 kt/yr mean).

## 6. City view

`scripts/v2_phase5_cities.py`: an outfall belongs to a city if it lies within R km of the
Natural Earth populated-place point or its HydroRIVERS basin has a reach within R km
(R = 15 km, 30 km sensitivity). Shares are fractions of each model's global total.

## 7. Auxiliary data products

- ERA5-Land runoff 2015–2025, upstream area-weighted along HydroRIVERS (`scripts/era5_upstream_runoff.py`).
  ERA5-Land monthly-averaged runoff is in m/day.
- MERIT Hydro elevation/slope at outfalls (`scripts/sample_merit_at_outfalls.py`); MERIT
  upstream area at outfalls is unreliable, so HydroRIVERS is used instead.
- Upstream OSM landfill area per outfall (`scripts/build_landfill_pressure.py`).
