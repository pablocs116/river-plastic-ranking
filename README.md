# River Plastic Emission Ranking — Updated Model (2025)

> An independent recalibration of the Meijer et al. (2021) global river plastic emission model against 64 location-matched observed fluxes, with updated waste statistics (World Bank What a Waste 3.0).
>
> **v2 (branch `v2`, Dec 2026)** fixes the v1 observation matching and supersedes the v1 numbers. See *v2 results* below, `methods.md` and `DEV_NOTES.md`.

[License: MIT](LICENSE)
[Python 3.10](https://www.python.org/)
[Raw data DOI: 10.5281/zenodo.20793131](https://doi.org/10.5281/zenodo.20793131)
[Status: In Progress](#)

---

## Data availability

Raw input datasets (Meijer 2021 shapefile, HydroRIVERS, WorldClim precipitation,
What a Waste 3.0, VIIRS nightlights, ERA5-Land runoff) are archived on Zenodo:
**[10.5281/zenodo.20793131](https://doi.org/10.5281/zenodo.20793131)** (CC BY 4.0,
`river-plastic-ranking-raw-data.zip`, ~2.86 GB). Download and unpack into `data/raw/`
to reproduce the processed feature matrix via `notebooks/02_feature_engineering.ipynb`.

---

## Motivation

Meijer et al. (2021) established the most widely used global ranking of rivers by plastic emission to the ocean — the foundation for The Ocean Cleanup's 30 Cities Program and similar initiatives. That model was calibrated on data from ~2015 and uses a hand-tuned probabilistic formulation.

Five years later:

- Waste management data has been substantially updated (World Bank What a Waste 3.0, published 2024 with data through 2022)
- Post-2021 field observations from additional rivers are now available for validation

This project starts from the Meijer 2021 outfall emissions, diagnoses a structural overestimation for high-emission rivers (log-log calibration slope 0.64, 95 % CI 0.42–0.91), and applies a linear calibration against 64 observed fluxes. The result is an updated ranking of 31,819 river outfalls with calibration, prediction and rank intervals.

---

## v2 results (Dec 2026)

| | Meijer 2021 | v1 | v2 |
|---|---|---|---|
| calibration slope b (log-log) | 1 | ~0.7 | **0.64** [0.42–0.91] |
| global total (kt/yr, median) | 1,006 | 890 | **401** [250–826]; ~824 as a mean |
| share of top 1,000 outfalls | 72 % | 51 % | 40 % |
| 8 announced 30 Cities cities, share of global | 15–18 % | 5–7 % | **4–6 %** |

- **Redistribution, not just a smaller total:** emission is spread over more rivers; the top
  Meijer rivers drop 6–23× (median 9× for the top 20). The lower total is mostly median vs mean (see `methods.md` §5).
- **Single-river ranks are uncertain** (Pasig/Manila is #1, 95 % rank interval 1–733);
  country and regional aggregates are robust.
- **Motagua is under-predicted:** observed 1,073 t/yr vs v2 89 vs The Ocean Cleanup's
  "up to 20,000"; no tested covariate closes the gap (`notebooks/10_motagua_case_study`).
- Covariates tested and rejected: upstream landfill area, ERA5 runoff, seasonality (MERIT slope/elevation only screened: |r| ≤ 0.13).

Outputs: `data/processed/v2/ranking_v2.csv` (all outfalls), `results/v2/` (CV tables,
country totals, top-50, city shares, figures).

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
│   └── processed/            # Feature matrix, recalibrated emissions, reordering outputs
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
│   └── 11_v2_figures.ipynb              # v2 figures → results/figures/v2/
│   (each NN_*.ipynb has a paired NN_*_executed.ipynb with outputs)
│
├── scripts/
│   ├── plastic_fraction_reorder.py      # Lightweight repro of the top-20 reordering (v1)
│   ├── match_observations_by_location.py, v2_phase*.py   # v2 pipeline (see Quickstart)
│   ├── era5_upstream_runoff.py, build_landfill_pressure.py  # v2 covariate builders
│   ├── extract_merit.py, merit_*.py     # MERIT Hydro extraction pipeline
│   └── download_*.py                    # Auxiliary dataset download helpers
│
├── src/models/baseline.py               # Meijer 2021 probabilistic reimplementation
├── src/v2/, src/eval/                   # v2 geography, predictors, observations, CV
│
├── docs/                                # paper_outline.md, literature reviews
├── methods.md, data_access.md           # Methods supplement, data download guide
├── DEV_NOTES.md, V2_PLAN.md             # Development log and v2 plan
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
   observations, selected by leave-one-country-out cross-validation, with country-cluster
   bootstrap uncertainty.

v1's nightlight term and high-income mismanagement fix were dropped in v2: neither
improves out-of-country error.

> Note: an earlier design explored XGBoost / conformal prediction. It was dropped. With
> n = 64 calibration rivers, ML did not outperform linear calibration.

---

## Citation

If you use this work, please cite:

```bibtex
@misc{castillo2026riverplastic,
  author    = {Cabriada, Pablo},
  title     = {Updated Global River Plastic Emission Ranking (2025)},
  year      = {2026},
  publisher = {EarthArXiv},
  note      = {Preprint. github.com/pablocs116/river-plastic-ranking}
}
```

Also cite the original model this work extends:

> Meijer, L.J.J., van Emmerik, T., van der Ent, R., Schmidt, C., Lebreton, L. (2021). More than 1000 rivers account for 80% of global riverine plastic emissions into the ocean. *Science Advances*, 7(18).

---

## Contact & collaboration

Pablo Cabriada · [github.com/pablocs116](https://github.com/pablocs116)

This is independent research. If you work on river plastic monitoring or ocean cleanup operations and are interested in collaborating — particularly on validation data or field observations — please open an issue or get in touch directly.