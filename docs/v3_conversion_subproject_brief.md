# Brief: recovering unusable observations (V3 side project)

For: the orchestrating Claude (Claude Projects), which plans and monitors the work and runs agents.
Code and data changes go through Claude Code in the repo (`river-plastic-ranking`).
Written 2026-12-09 at database state `b21782c`: 219 observations; model test 87 observations / 65 river units.

## 0. Access rules (read first; they apply to every agent)

- **Agents must not open the project repository** (GitHub `river-plastic-ranking`, any branch, raw files or
  commits) **or its Zenodo release** (doi 10.5281/zenodo.24983625). Both contain the Meijer and Lebreton values for
  every observation, and the model comparisons. Agents work only from the agent pack (`observations_blinded.csv`,
  `sources.csv`, `README_for_agents.md`) and from the primary literature.
- **Agents must not look up model outputs from anywhere else either:**
  - Meijer et al. 2021 supplementary data or outlet maps;
  - Lebreton et al. 2017 data;
  - The Ocean Cleanup model pages;
  - any paper's quoted "model predicts X t/yr for this river".
  If a source paper quotes a model value next to the data, the agent ignores it and does not record it.
- **Why:** the repository is public, so this blind holds only if every agent follows these rules. An agent that
  sees model values while choosing a conversion can tune it, knowingly or not, toward the model. That would
  invalidate the test the whole project exists to make.
- **Code and data changes go through Pablo,** who passes them to Claude Code in the repo. Agents deliver CSV or
  Markdown files and never commit anything.

## 1. Goal

Make more of the V3 database usable for testing global river-plastic models (Meijer et al. 2021). Recover
observations that are currently excluded and turn them into annual plastic mass flux, `plastic_t_yr`, with an
honest uncertainty, without biasing the model test.

The output is a set of **pre-specified, validated conversion rules**, applied in the repo pipeline. It is *not* a
hand-tuned value for each observation.

## 2. What is unusable today, and why

| Pool | n | Blocker | Fixable by |
|---|---|---|---|
| Item counts (items/h) | 47 primary obs, 28 rivers | no mass; partial width and depth | items → mass conversion (Workstream B) |
| … of which without coordinates | 31 (van Calcar 2019: 24; Pinto 2024: 3; Pogojeva 2023: 3; Jia 2025: 1) | cannot be matched to a river reach | coordinate recovery (Workstream A) |
| Sari 2022 (mass) | 6 | no coordinates | Workstream A |
| Delta and distributary sites (Mekong, Can Tho, Rhine delta) | ~10 | one reach does not represent the river | **not fixable by conversion.** A delta-routing model is a separate question; keep them excluded |
| Urban channels below HydroRIVERS resolution (Feza, Belém canals) | ~5 | no model reach | not fixable; keep them excluded |
| Lower bounds (traps, partial width) | several | censored | leave as is; the analysis already handles censoring |

**There is no campaign in the database with both item counts and weighed mass.** The item-mass conversion must
therefore be calibrated on *external* paired data, collected in Workstream B.

## 3. The central risk, and the rule that addresses it

The V3 analysis found that values converted from counts sit **0.63 dex (≈4×) below weighed values**, relative to
Meijer: log10(obs) = log10(Meijer) − 0.42 − 0.63·[converted]. That gap is either a real bias in the conversions or
a selection effect, and it is one of the paper's results.

If many agents try many conversions and keep whichever "works", the test is contaminated. With enough freedom you
can make any number match Meijer (garden of forking paths). So:

1. **Blind to the model.** No agent sees `meijer_ton_yr`, Lebreton values, or any comparison with a model while it
   builds or selects an estimator. Agents use `observations_blinded.csv`. It is built by
   `scripts/v3_make_agent_pack.py`, which removes the model columns, the model outlet IDs and the model citations
   in text, and replaces outlet IDs with opaque unit codes (U001…). See section 0.
2. **Pre-register before fitting.** Each estimator family is written down first: its physics, its inputs, its
   free parameters and the data used to fit them. It is committed as a Markdown file before it is fitted.
3. **Score only on held-out ground truth.** Ground truth means *weighed* mass, or a measured item mass, from paired
   studies, never a model output. Use leave-one-study-out validation; score with the median absolute log error and
   the share of predictions within 2× and 3×.
4. **One rule per class, not per observation.** The rules are applied identically to every observation in a class.
   No tweaks for a single observation.
5. **The uncertainty travels with the value.** Each converted value has a range (e.g. 5–95 %), and it keeps the
   `converted` flag, so the method offset is still estimated and reported, not hidden.

## 4. Workstreams

### A. Coordinate recovery (do this first: highest yield, lowest risk)

- **What:** find coordinates for the 37 sites listed above, from figures, site maps, supplements, station names,
  bridge names and author theses.
- **Output:** `site_lat`, `site_lon`, a `coord_quality` text, and the evidence (page, figure, map link).
- **Rule:** two agents locate each site independently. Accept only when they agree within about 2 km. Otherwise
  flag the site for Pablo.
- **Repo:** rows are edited in `data/reference/v3/extractions.csv`, then the pipeline is rerun (Claude Code).
  Coordinates alone make the mass rows (Sari) usable straight away, and the item rows usable once Workstream B
  exists.

### B. Items → mass (the substantive science)

1. **Collect paired data.** Find studies that report, for the same samples, item counts *and* weighed mass (or a
   mean item mass), with size cut-off, region, method and season. Candidates to check:
   - van Emmerik / Schreyers Saigon and Red River;
   - Vriend et al. Rhine;
   - Kiessling et al. 2021 (Plastic Pirates);
   - Stibora et al. 2026, whose item-mass bounds of 0.53–6.3 g are a reference, not ground truth;
   - Gnann 2026 (KRAKE trap: items and weights per category, already downloaded);
   - Pinto 2024; TUD-HCMC;
   - the OSPAR beach-litter mass/count literature, only as a prior.

   Output: `item_mass_reference.csv` (study, river, country, size cut-off, method, n items, total mass, mean and
   median g/item, notes, source page).
2. **Estimator families.** Pre-register 2–4 of them. Examples:
   - **B1:** a global mean item mass with an empirical spread (the simplest baseline, roughly what Meijer did with
     5 g × 1.5 for Motagua).
   - **B2:** item mass conditioned on size cut-off and region or income group (a hierarchical log-normal).
   - **B3:** item mass from the category mix, where counts are broken down by category (category-specific masses).
   - **B4 (optional, physics):** a correction for the share of plastic that is not visible, below the surface and
     in sub-surface transport. The ×1.5 factor is the usual assumption. Derive a distribution from paired
     surface/depth studies; do not assume it.
3. **Validate.** Leave one study out; choose the family by held-out error, *before* anyone looks at model
   comparisons.

### C. Counts → annual flux (time and width)

- An item rate during sampling (items/h, daytime, often a few days) has to become an annual flux. Components:
  - coverage of the river width (the share of the width observed);
  - day/night and hours observed;
  - seasonal annualisation (the repo already uses an ERA5 `season_factor_era5` for snapshots; reuse it rather
    than inventing a new one).
- Validate the annualisation on long series that exist in the database: Baltimore trash wheels (daily),
  Three Rivers camera series, KRAKE, and Rhine monthly counts. Subsample them as if they were short campaigns,
  then measure how far the annualised value lands from the true annual total.

### D. Red team (one agent, at the end)

- Try to break the result:
  - Does the method offset vanish only because of the new rules?
  - Does any single study drive the item-mass rule?
  - Do the conclusions change if B1 is used instead of the chosen family?
- Write a short report.

## 5. What success looks like

- The coordinate pass finishes with most of the 37 sites located. That could raise the model test to roughly
  90–100 river units; the exact number depends on which sites can be matched.
- A validated items → mass rule with a held-out error stated in dex, e.g. "median factor 2.3 error".
- A clear statement of whether the converted-vs-weighed offset is explained by item mass, by visibility and depth,
  or by neither.
- A negative result is a valid result. If the held-out error is above about 1 dex, the honest conclusion is that
  item counts cannot test mass models, and the paper says so.

## 6. Hand-offs to the repo (Claude Code)

- New reference tables go in `data/reference/v3/` (`item_mass_reference.csv`, pre-registration notes in
  `docs/v3_conversion/`).
- Conversion code goes in a new script, `scripts/v3_convert_items.py`. It runs after `v3_qc.py`, writes
  `plastic_t_yr` with range columns, and keeps `mass_basis='converted'` and a `conversion_rule` id.
- Rerun `v3_accuracy.py`, `v3_rank_tests.py` and `v3_along_river.py` with and without the recovered observations,
  and report both.
- Repo conventions: the venv is `.river-env/bin/python`; downloaded files go into their own folder under
  `data/raw/v3/manual/...` (gitignored); commits go to `main`.

## 7. What not to do

- Do not fit any conversion parameter against Meijer or Lebreton values.
- Do not give each observation its own bespoke treatment.
- Do not convert delta, distributary or sub-resolution channel sites to make them fit. Their exclusion is about
  where the site sits on the river network, not about units.
- Do not drop the `converted` flag once a value has been converted.
