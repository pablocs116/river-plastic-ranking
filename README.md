# River Plastic Emission Ranking — Updated Model (2025)

> An independent recalibration of the Meijer et al. (2021) global river plastic emission model against 64 location-matched observed fluxes, with updated waste statistics (World Bank What a Waste 3.0).
>
> **v3 (Dec 2026)** publishes an open, harmonised database of 219 measured river plastic fluxes
> (v3.1.0, [10.5281/zenodo.25418308](https://doi.org/10.5281/zenodo.25418308); first release v3.0.0, [10.5281/zenodo.24983625](https://doi.org/10.5281/zenodo.24983625))
> and uses it to re-test Meijer 2021.
>
> **v2 (branch `v2`, Dec 2026)** fixes the v1 observation matching and supersedes the v1 numbers. See *v2 results* below, `methods.md` and `DEV_NOTES.md`.

[License: MIT](LICENSE)
[Python 3.10](https://www.python.org/)
[Raw data DOI: 10.5281/zenodo.20793131](https://doi.org/10.5281/zenodo.20793131)
[V3 database DOI: 10.5281/zenodo.25418308](https://doi.org/10.5281/zenodo.25418308)
[Status: In Progress](#)

---

## Data availability

Raw input datasets (Meijer 2021 shapefile, HydroRIVERS, WorldClim precipitation,
What a Waste 3.0, VIIRS nightlights, ERA5-Land runoff) are archived on Zenodo:
**[10.5281/zenodo.20793131](https://doi.org/10.5281/zenodo.20793131)** (CC BY 4.0,
`river-plastic-ranking-raw-data.zip`, ~2.86 GB). Download and unpack into `data/raw/`
to reproduce the processed feature matrix via `notebooks/02_feature_engineering.ipynb`.

The **V3 flux observation database** is archived separately:
**[10.5281/zenodo.25418308](https://doi.org/10.5281/zenodo.25418308)** (CC BY 4.0, v3.1.0; first release v3.0.0:
[10.5281/zenodo.24983625](https://doi.org/10.5281/zenodo.24983625)). The same
files live in `data/reference/v3/`; see `data/reference/v3/README.md` for columns, methods and limitations.

---

## Motivation

Meijer et al. (2021) established the most widely used global ranking of rivers by plastic emission to the ocean — the foundation for The Ocean Cleanup's 30 Cities Program and similar initiatives. That model was calibrated on data from ~2015 and uses a hand-tuned probabilistic formulation.

Five years later:

- Waste management data has been substantially updated (World Bank What a Waste 3.0, published 2024 with data through 2022)
- Post-2021 field observations from additional rivers are now available for validation

This project starts from the Meijer 2021 outfall emissions and calibrates them against 64 observed fluxes (13 countries). Meijer's top-ranked estimates regress toward the mean (calibration slope 0.86, 95 % CI 0.58–1.07): a river Meijer ranks at the top emits, on average, several times less than its Meijer value. The result is an updated ranking of 31,819 river outfalls with calibration, prediction and rank intervals, and an explicit account of how thin the observational evidence is.

---

## v3: flux observation database and re-validation (Dec 2026)

V2 found that only 25 of Meijer's 64 calibration values are measurements (12 countries, large rivers
surface-only). V3 builds an **open, harmonised database of measured river plastic fluxes** and re-tests
Meijer 2021 against it (`V3_PLAN.md`, `DEV_NOTES.md`).

**Database (first release v3.0.0, [10.5281/zenodo.24983625](https://doi.org/10.5281/zenodo.24983625)):** 166 observations
from 22 sources (76 rivers, 30 countries, 2015–2025), each traceable to a page or table of its source and
re-located in the source text by an automated audit. Observations are harmonised to plastic t/yr, matched
to HydroRIVERS and the Meijer outfalls, seasonally annualised, tiered (A/B/C) and given an uncertainty;
80 observations in 59 independent units (54 rivers, 24 countries) are usable for model comparison.

**What the re-validation shows so far** (Tobit fit with lower-bound censoring, unit bootstrap):

- **Meijer's per-river values are noisy.** Within groups of comparable data the calibration slope is
  0.51–0.72, consistent with ~0.6 dex (~factor 4) of scatter in Meijer's estimates. The top of a ranking
  built from noisy estimates is inflated (regression dilution), which matches the v2 finding.
- **Measurement method matters as much as the model.** On the same river, surface visual counts are
  ~4–13× lower than net or trap estimates (Saigon, Danube, Rhine; mean −0.82 dex). Across all units,
  surface counting sits −0.74 dex [−1.15, −0.34] below Meijer at slope 1; capture methods outside Europe
  sit at Meijer's level (−0.03 [−0.47, 0.43]).
- The pooled slope of ~1.0 is not evidence that Meijer is unbiased: it comes from joining groups with
  different method offsets.

Analysis and figures: `notebooks/12_v3_revalidation_executed.ipynb`, `results/figures/v3/`.

![Observed vs Meijer by measurement method](results/figures/v3/fig2_observed_vs_meijer.png)

A method-corrected, recalibrated ranking is planned as a later, explicitly provisional product once more
weighed tropical flux data are available.

## v2 results (Dec 2026)

The primary fit was chosen after six red-team tests of the method (`DEV_NOTES.md`, "Red-team 1–6"):
partial-year campaigns are seasonally corrected and observations are weighted by their stated precision.

| | Meijer 2021 | v1 | v2 (primary) | v2 (Japan as one source) | v2 (measured only, n = 25) |
|---|---|---|---|---|---|
| calibration slope b (log-log) | 1 | ~0.7 | **0.86** [0.58–1.07] | 0.89 | 0.90 [0.59–1.13] |
| out-of-country error (dex) | — | — | 0.50 | — | 0.71 |
| global total, median (kt/yr) | 1,006 | 890 | 524 [320–1,080] | 607 | 609 [259–1,350] |
| global total, expected (kt/yr) | — | — | ~910–1,010 | — | — |
| share of top 1,000 outfalls | 72 % | 51 % | 61 % | 63 % | 64 % |
| 8 announced 30 Cities cities, share of global | 15–18 % | 5–7 % | **9.6–12.4 %** | — | — |

What the data support:
- **Regression to the mean at the top.** Meijer's top-20 outfalls drop 1.9–4.8× (median 3.3×). Pasig/Manila
  stays #1 but falls 62.6 → 13.1 kt/yr; Manila's share of the global total falls 10.1 % → 4.6 %.
- **Somewhat less concentration** (top-1,000 share 72 % → 61 %), partly from extrapolating below the
  observed range.
- **Motagua is under-predicted:** observed 826 t/yr (seasonally corrected; 1,073 as published) vs v2 128 vs
  Meijer 232 vs The Ocean Cleanup's "up to 20,000"; no tested covariate closes the gap.

What they do **not** support:
- **A lower global total.** Converted to expected values, v2 brackets Meijer's 1,006 kt/yr.
- **A structural bias in Meijer's model.** A slope below 1 is also what model noise alone produces
  (regression dilution), and the CI reaches 1.
- **Precise single-river ranks.** Pasig's 95 % rank interval is 1–146; country and regional totals are more robust.
- **South Asia, Sub-Saharan Africa, Middle East:** no observations, so these are extrapolations.

The 39 Japanese values are model estimates (Nihei et al. 2020: microplastic regression × literature macro/micro
ratio), not measurements, so the measured-only scenario (`v2m_*` columns) runs in parallel.
The calibration is a monotone transform of one predictor, so every scenario gives the **same order** of rivers:
only magnitudes, shares and intervals change. XGBoost and other flexible models were re-tested and lose out of
country (`scripts/v2_ml_comparison.py`).

Limits: 25 measurements from 12 countries, all large rivers measured at the surface only; stated
observational uncertainty ~×4 per observation; measurement methods not recorded.
Covariates tested and rejected: upstream landfill area, ERA5 runoff, seasonality (MERIT slope/elevation only screened: |r| ≤ 0.13).

Outputs: `data/processed/v2/ranking_v2.csv` (all outfalls), `results/v2/` (CV tables,
country totals, top-50, city shares, red-team results), `results/figures/v2/`.

---

## Data sources (all open)


| Dataset                 | Source                                                                                  | Used for                                        |
| ----------------------- | --------------------------------------------------------------------------------------- | ----------------------------------------------- |
| Meijer 2021 outputs     | [figshare 10.6084/m9.figshare.14515590](https://figshare.com/articles/dataset/14515590) | Baseline reproduction + validation flux obs     |
| MERIT Hydro v1.0.1      | [global-hydrodynamics.github.io](https://global-hydrodynamics.github.io/MERIT_Hydro/)   | Elevation/slope at outfalls (tested, not used)  |
| HydroRIVERS v1.0        | [hydrosheds.org](https://www.hydrosheds.org/products/hydrorivers)                       | Reach topology, upstream aggregation, basins    |
| ERA5-Land monthly       | [ECMWF CDS](https://cds.climate.copernicus.eu)                                          | Upstream runoff 2015–2025 (tested, not used)    |
| What a Waste 3.0        | [World Bank](https://datatopics.worldbank.org/what-a-waste/)                            | Waste generation + management rates             |
| WorldClim v2.1          | [worldclim.org](https://worldclim.org)                                                  | Precipitation climatology                       |
| NASA VIIRS nightlights  | [NASA Earthdata](https://earthdata.nasa.gov)                                            | v1 nightlight term (dropped in v2)              |
| Natural Earth 10m       | [naturalearthdata.com](https://www.naturalearthdata.com)                                | Countries, admin-1, cities                      |
| OSM landfills (Overture Maps) | [overturemaps.org](https://overturemaps.org) (ODbL)                               | Landfill-pressure covariate (tested, not used)  |
| Field flux observations | Meijer 2021 Table S3                                                                    | Calibration (64 observations)                   |


All data is freely available. See `data_access.md` for download instructions, or recover
everything at once from the Zenodo deposit (below).

---

## Repo structure

```
river-plastic-ranking/
│
├── data/
│   ├── raw/                  # Source datasets — not committed; archived on Zenodo (see Data availability)
│   ├── processed/            # Feature matrix, recalibrated emissions, reordering outputs
│   └── reference/v3/         # V3 flux observation database (README.md, sources.csv, *.csv)
│
├── notebooks/
│   ├── 01_baseline_reproduction.ipynb   # Reproduce the Meijer 2021 baseline
│   ├── 02_feature_engineering.ipynb     # Build the feature matrix (needs raw data; memory-heavy)
│   ├── 03_model_training.ipynb          # Baseline model runs / diagnostics
│   ├── 04_observed_flux_model.ipynb     # Calibration against observed flux
│   ├── 05_updated_ranking.ipynb         # Recalibrated ranking
│   ├── 06_paper_analysis.ipynb          # Calibration + recalibrated estimates
│   ├── 07_updated_ranking.ipynb         # Ranking with data-quality fixes
│   ├── 08_improved_model.ipynb          # Plastic-fraction + nightlight correction (v1)
│   ├── 09_paper_figures.ipynb           # Manuscript figures (v1)
│   ├── 10_motagua_case_study.ipynb      # v2: Motagua model vs observation vs claims
│   ├── 11_v2_figures.ipynb              # v2 figures → results/figures/v2/
│   └── 12_v3_revalidation.ipynb         # v3 re-validation + figures → results/figures/v3/
│   (each NN_*.ipynb has a paired NN_*_executed.ipynb with outputs)
│
├── scripts/
│   ├── plastic_fraction_reorder.py      # Lightweight repro of the top-20 reordering (v1)
│   ├── match_observations_by_location.py, v2_phase*.py   # v2 pipeline (see Quickstart)
│   ├── v3_build_observations.py, v3_match_sites.py, v3_qc.py   # v3 database pipeline
│   ├── v3_audit_extractions.py, v3_release.py                  # v3 source audit, Zenodo package
│   ├── v3_revalidate*.py, v3_redteam.py                        # v3 re-validation and red-team tests
│   ├── era5_upstream_runoff.py, build_landfill_pressure.py  # v2 covariate builders
│   ├── extract_merit.py, merit_*.py     # MERIT Hydro extraction pipeline
│   └── download_*.py                    # Auxiliary dataset download helpers
│
├── src/models/baseline.py               # Meijer 2021 probabilistic reimplementation
├── src/v2/, src/eval/                   # v2 geography, predictors, observations, CV
│
├── docs/                                # paper_outline.md, literature reviews
├── methods.md, data_access.md           # Methods supplement, data download guide
├── DEV_NOTES.md, V2_PLAN.md, V3_PLAN.md # Development log and plans
├── environment.yml / requirements.txt   # Reproducible environment (Python 3.10)
├── CITATION.cff
└── LICENSE
```

---

## Quickstart

The headline result (top-20 reordering) reproduces in seconds and does **not** need the
memory-heavy feature-engineering step:

```bash
git clone https://github.com/pablocs116/river-plastic-ranking.git
cd river-plastic-ranking

# Environment (Python 3.10)
python -m venv .river-env && .river-env/bin/pip install -r requirements.txt
#   or:  conda env create -f environment.yml && conda activate riverplastic

# Recover raw inputs from Zenodo, unpack into data/raw/
#   (2.86 GB — see Data availability). Then reproduce the core reordering:
.river-env/bin/python scripts/plastic_fraction_reorder.py

# v2 pipeline (after the v1 processed CSVs exist; see DEV_NOTES for full run order)
.river-env/bin/python -m src.v2.geo                       # NE-10m countries/admin-1 (cached)
.river-env/bin/python scripts/match_observations_by_location.py
.river-env/bin/python scripts/v2_phase2_evaluation.py     # CV framework
.river-env/bin/python scripts/v2_phase5_ranking.py        # ranking_v2.csv + summaries
.river-env/bin/python scripts/v2_phase5_cities.py         # 30 Cities view
```

Rebuilding the full feature matrix (`notebooks/02_feature_engineering.ipynb`) reads the
1.5 GB HydroRIVERS geodatabase and needs **>8 GB RAM** — run it on a higher-memory machine
or in Google Colab.

---

## Methods summary

Full description in `methods.md`. This is a **recalibration**, not a machine-learning model:

1. **Input correction:** replace Meijer's constant 12 % plastic fraction with each country's
   What a Waste 3.0 value; countries from Natural Earth 10m.
2. **Observational calibration:** `log10(F) = a + b·log10(E)` on 64 location-matched
   observations, with partial-year campaigns seasonally corrected and observations weighted by
   their stated precision; selected by leave-one-country-out cross-validation, with
   country-cluster bootstrap uncertainty. The method was stress-tested with six red-team checks.

v1's nightlight term and high-income mismanagement fix were dropped in v2: neither
improves out-of-country error.

> Note: an earlier design explored XGBoost / conformal prediction. It was dropped. With
> n = 64 calibration rivers, ML did not outperform linear calibration.

---

## Citation

If you use the flux observation database, cite it and the original studies in `data/reference/v3/sources.csv`:

```bibtex
@dataset{cabriadasierra2026fluxdb,
  author    = {Cabriada Sierra, Pablo},
  title     = {Harmonised river macroplastic flux observations (V3 database)},
  year      = {2026},
  version   = {3.1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25418308}
}
```

If you use the recalibration code or the v1/v2 inputs, cite the repository and the raw-data archive:

```bibtex
@dataset{cabriadasierra2026rawdata,
  author    = {Cabriada Sierra, Pablo},
  title     = {River Plastic Emission Ranking --- Updated Model (raw input datasets)},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.20793131},
  note      = {Code: https://github.com/pablocs116/river-plastic-ranking}
}
```

No preprint or peer-reviewed article exists yet; this section will be updated when one does.

Also cite the original model this work extends:

> Meijer, L.J.J., van Emmerik, T., van der Ent, R., Schmidt, C., Lebreton, L. (2021). More than 1000 rivers account for 80% of global riverine plastic emissions into the ocean. *Science Advances*, 7(18).

---

## Contact & collaboration

Pablo Cabriada · [github.com/pablocs116](https://github.com/pablocs116)

This is independent research. If you work on river plastic monitoring or ocean cleanup operations and are interested in collaborating — particularly on validation data or field observations — please open an issue or get in touch directly.