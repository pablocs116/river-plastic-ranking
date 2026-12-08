# V3 plan — direction change: from recalibration to an observation database

**Decided 2026-12-08** (after V2 red-teams 1–8). Read with `CLAUDE.md`, `DEV_NOTES.md` and `V2_PLAN.md`.

## Why the direction changed

V2 showed that the calibration evidence behind Meijer et al. (2021), and therefore behind any
recalibration of it, is thin:

- Of the 64 observations in Meijer's SI, **39 (Japan) are model estimates**: microplastic surveys ×
  a literature macro/micro ratio × modelled discharge (Nihei et al. 2020). That leaves **25 measurements
  from 12 countries** (red-team 8).
- Every large river among the 25 was measured **at the surface only**. A size-dependent undercount of
  ×2–4 would erase the main result (slope < 1), and the data cannot test it (red-team 7).
- Stated observational precision is ~×4 per observation (red-team 5). There are no observations from
  South Asia, Sub-Saharan Africa or the Middle East (red-team 4).

A recalibration that can only re-analyse Meijer's own 25 measurements can say "the evidence is thin",
not what the right answer is. Asking The Ocean Cleanup for data on that basis is weak.

**New goal:** build an **open, harmonised, method-tagged global database of measured river macroplastic
fluxes** (including measurements published after Meijer's 2020 cut-off and public interceptor/trap data).
Then use it to test Meijer 2021 *and* other global models (Lebreton et al. 2017, Mai et al. 2020,
MARINA-Plastics), with V2's methods (location matching, seasonal correction, precision weights,
leave-one-country-out validation, red-team checks).

New story: *"I built the first harmonised database of river plastic flux measurements and used it to
test the global models; your interceptor data would fill the large-river gap."*

## What carries over from V2 (keep, do not redo)

- Location-matched outfall matching (`s3_observation_sites.csv`, `src/v2/obs_dataset.py`), NE-10m
  countries, WaW 3.0 plastic ratio, HydroRIVERS attributes.
- Primary fit definition (`src/v2/primary.py`): seasonal correction, precision weights, the
  measured-only scenario, LOCO validation, cluster bootstrap.
- Red-team scripts (`scripts/v2_redteam_*.py`): re-run all of them on the new database.
- The V2 outputs (ranking, Zenodo package) remain the reference point; the V2 email to The Ocean
  Cleanup is **on hold** until L4.

## Phases

### L1 — Literature search (candidate list)
- [x] Systematic search for studies **reporting a river macroplastic flux** (mass or items per time at a
      known site), 2014–2026, any method. Sources: Scholar/OpenAlex queries, citation chains of Meijer 2021,
      van Emmerik reviews, EU RIMMEL / JRC (González-Fernández et al. 2021), trash wheels and traps,
      The Ocean Cleanup publications, grey literature. Search terms and repositories: `docs/literature_search_guide.md`.
- [x] **Done 2026-12-08:** `reports/River macroplastic flux measurements.md` (≈75 study × river candidates,
      compilations, model estimates kept separate, ranked extraction list; notes in `research_notes/`).
      Most values are from abstracts and flagged VERIFY. Key lead: Rhine trap (Gnann et al. 2026) 446–697 t/yr
      vs visual counts 0.5–3.5 t/yr: method can shift a large river's flux by >100×.
- [x] Output (2026-12-08, as `data/reference/v3/lit_candidates.csv`: 23 extracted / 22 to_extract / 26 rejected): `data/reference/lit_candidates.csv`, one row per study × river, with the columns below
      filled as far as the abstract/paper allows, plus `status` (to_extract / extracted / rejected + reason).

### L2 — Extraction and harmonisation
**Status 2026-12-08:** started. `data/reference/v3/extractions.csv` (as reported) →
`scripts/v3_build_observations.py` → `data/reference/v3/observations.csv` (62 obs, 42 rivers: Stibora 2026 SI
Table S4 (36 European rivers, mostly RIMMEL), Gnann 2026 Rhine trap (5 extrapolation variants), Cordova &
Nurhati 2019 Jakarta (full-width nets, 3 outlet units), Baltimore Trash Wheels (3 wheels, yearly)).
Blocked/human items: `docs/v3_manual_checklist.md`, findings in `data/reference/v3/manual_findings.csv`.
**Update 2026-12-08 (manual checklist done except M8):** 120 obs, 57 rivers. Added Clean Currents Coalition
(29 river-years, 8 rivers, wet-weight collection totals = lower bounds), Cordova et al. 2022 Citarum (to sea),
Aisyah 2022 Citarum mouth (items only), Sari 2022 Jakarta booms (6 one-day inland catches, no coordinates).
Multi-site observations (one value for several outlets/devices) take sub-site coordinates from
`data/reference/v3/multi_sites.csv`; `scripts/v3_match_sites.py` sums Meijer over the union of their outfalls.
- [x] Per observation: `obs_id, river, country, site_lat, site_lon, site_type (mouth/estuary/inland),
      period_start, period_end, n_sampling_days, method_class (surface_visual / surface_net /
      collection_surface / multi_compartment / full_depth / model_estimate), depth_covered_m,
      width_covered_frac, size_cutoff_cm, quantity (mass / items), value, unit, plastic_only (y/n),
      mass_conversion (local / regional / global item mass), uncertainty_lo, uncertainty_hi,
      depth_or_width_correction_applied, capture_device_lower_bound, mass_estimator (mean/median item mass,
      weighed), paired_method_group, source_doi, page_table, extracted_by, notes`.
- [x] Harmonise to **t/yr of plastic**, keeping the raw value and every conversion step; flag
      items→mass conversions and annualisation from short campaigns (seasonal factor as in V2).
- [x] Deduplicate against Meijer S1–S3 (same campaign reported twice). 2026-12-08: `meijer_overlap` and
      `variant_role` in `observations_qc.csv` (`scripts/v3_qc.py`).

### L3 — Quality control and matching
- [x] Geocode and match each site to HydroRIVERS / Meijer outfalls (2026-12-08: 97 of 120 matched; not matched by
      design: Mekong (inland delta) and Harris Creek excluded, Sari 2022 points have no coordinates; Jakarta canals are
      coarser than HydroRIVERS (7 outlets -> 4 Meijer outfalls)) (inland sites: upstream outfall
      share, see V2 Phase 3.1).
- [x] Quality tier per observation (A: full-year, measured mass; B: ≥ 3 months or seasonal coverage;
      C: snapshot / items only). Precision σ_obs from reported bounds, else by tier.
      2026-12-08: done in `scripts/v3_qc.py` (A 62, B 43, C 15; 71 usable for model tests). Seasonal
      correction for partial-year obs uses ERA5 basin runoff (V2 red-team 1); Meijer monthly values only exist for S3 rivers.

- [x] Audit of all extracted values against source text (2026-12-08): no unresolved value (`scripts/v3_audit_extractions.py`).

### L4 — Re-validation
- [ ] Re-run the V2 calibration and all red-teams on the new database, by method class and tier.
      **First pass 2026-12-08** (`scripts/v3_revalidate.py`, Tobit with lower bounds censored): 52 units, slope
      1.03 [0.84, 1.26], offset -0.70 dex (obs ~5x below Meijer); surface-visual only: slope 0.57 [0.12, 0.83].
      **Second pass** (`scripts/v3_revalidate2.py`): method class and river size confounded (visual = small
      rivers); method offsets at slope 1: visual -1.09, full-width nets -0.08 dex; LOCO slope 0.95-1.07, offset
      driven by RIMMEL; V2 S3 + V3 pooled slope 0.79 [0.64, 0.94].
      **Red-teams** (`scripts/v3_redteam.py`): method and region are aliased (32/33 visual units European);
      same-river pairs give a visual undercount of -0.64 dex; slopes within homogeneous groups (0.51-0.72) all
      imply ~0.6 dex Meijer noise (regression dilution); pooled V3 slope ~1 comes from joining two offset clusters.
      Open: ~-0.3 dex residual offset; data to break the method/region aliasing (see DEV_NOTES).
      **Tropical round** (Mani 2026, Schreyers 2024 Saigon): surface counting -0.72 dex [-1.33, -0.23] in
      the tropics as well; Europe -0.48 [-1.12, 0.13]; tropical capture methods at Meijer level.
      **User-download round:** Saigon 2018 nets + Rhine 2018 nets + Jakarta 2020; three same-river pairs
      (Saigon -1.12, Danube -0.73, Rhine -0.62 dex); surface counting -0.68 [-1.09, -0.27], Europe -0.35 [-0.81, 0.05].
- [ ] Add other global models as competitors (needs their per-river outputs).
- [ ] Decide what the database supports: recalibrated ranking, or validation/evidence map only.

### L5 — Publication and outreach
- [ ] Release the database (Zenodo, CC-BY) with a data paper / methods note.
- [ ] Revised email to The Ocean Cleanup (draft in conversation 2026-12-08; recipient Laurent Lebreton,
      Head of Research, Cc Renata Correia, Head of River Analysis & Performance; addresses unverified).

## Ground rules (in addition to V2's)
- Every number in the database must be traceable to a page/table of a source; no value without `source_doi`.
- Never treat model outputs (e.g. Nihei 2020) as measurements: tag them `model_estimate`.
- Keep the raw reported value; harmonisation is code (`src/v3/`), not hand-edited numbers.
