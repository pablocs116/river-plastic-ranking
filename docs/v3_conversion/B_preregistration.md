---
title: "Workstream B: pre-registration of item-mass families (B1–B3)"
date: 2026-12-11
status: FROZEN 2026-12-11 (before any reference row was collected or fitted). Any later change goes in §9 with both versions reported.
blind: written without access to Meijer 2021 / Lebreton 2017 values, model columns, or V3 model comparisons. Inputs seen: brief, agent pack (observations_blinded.csv, sources.csv), Workstream E pre-registration and final report (visibility only).
---

# Workstream B: pre-registration (items → mass)

## 0. Scope and combination with E

Final conversion for a visual / item-count observation (frozen by the brief, E and this document):

    plastic mass flux = plastic item flux (annual, Workstream C) × m_item (B) × R_mass (E, rule E0_mass_v2 = ×1.33)

- **B estimates m_item**: the arithmetic mean mass (g) of one **plastic item visible at the water surface**, in the
  size class a visual observer counts. Arithmetic mean, because flux = count × mean mass (a median would bias low).
- **No ×1.5 factor and no visibility correction inside B.** E owns surface→total. Because E's R_mass is defined
  as (total mass) / (surface-visible mass), B must deliver *surface* item mass. Submerged items are much lighter
  (Schreyers et al. 2024 Waal/IJssel: ~7.1 g surface vs ~0.1 g suspended), so depth-net or whole-column item
  masses would double count E and bias B low.
- B also delivers sub-rule **P** (plastic share of items) for count rows reported as all litter (§5).

## 1. Ground truth: `item_mass_reference.csv`

One row = one **sample set**: study × river × site × (season, if reported separately), with n items counted and
the total weighed mass of the *same* items, or a reported mean g/item from weighing.

**Inclusion (all required)**
1. Items were physically collected and weighed (or individually weighed subsample ≥ 30 items). Mass assumed from
   literature or from another study is **not** ground truth (recorded with `derived = y`, excluded from fitting;
   e.g. studies that multiply counts by a borrowed mean mass).
2. Riverine, estuarine or urban-canal water, **surface layer**: surface nets/trawls (top ≤ 1 m), floating booms,
   barriers, surface traps and skimmers, hand-picking of floating items from boats. Class recorded in `method`.
3. Macro size class: lower size cut-off ≥ 0.5 cm (recorded as `size_cutoff_cm`; mesh size if that is the limit).
4. Plastic counted and weighed separately from other litter. If only all-litter totals exist, the row is kept as
   `material = all_litter` and used only for sub-rule P and as a sensitivity, not for the primary fit.
5. Primary literature, report, thesis or dataset with a page/table/figure reference.

**Recorded but excluded from the primary fit (sensitivity classes)**
- `layer = depth` (middle/bottom nets, depth-integrated): reported for E, never used for m_item.
- `layer = bank` (riverbank / beach / dumpsite items): used only in sensitivity S2 (OSPAR-type prior).
- `derived = y`: never used.
- Wet vs dry mass: as reported; flagged `mass_state` (dry / wet / drained / unknown); sensitivity S3 drops wet.

**Independence.** Studies that re-use the same items (same campaign reported in two papers) count once; the fold
for validation is the **study** (first-author group × campaign), not the row.

## 2. Covariates (fixed now)

- `size_cutoff_cm` (lower limit; mesh size for nets; 2.5 cm default for visual-style protocols only if the paper
  says so; otherwise unknown).
- `income_group`: World Bank group of the country at sampling time, collapsed to **HIC** vs **non-HIC**.
- `region`: Europe / Asia / Africa / Americas / Oceania (reported, not a primary covariate).
- Category breakdown (for B3): counts and mass per category, harmonised to six classes:
  **film/soft** (bags, foils, wrappers, sachets), **rigid/hard** (fragments, hard pieces, caps, lids),
  **bottles** (PET/HDPE bottles), **food containers/cups** (incl. cutlery, straws), **foam** (EPS/PS foam),
  **other** (textiles/rope/nets, unidentified, hygiene). A source's categories are mapped once, mapping table
  delivered with the CSV.

## 3. Families (written before any data was collected)

Notation: y_s = log10(m̄_s), the log of the mean item mass of study s (rows within a study averaged in log,
weighted by log n items). Fits are random-effects (study effect), estimated by REML / DerSimonian–Laird on y_s
with within-study variance from the rows' spread (floor 0.05² dex²).

**B1: global constant.** y = μ + u_s, u_s ~ N(0, τ²). One location parameter (+τ). Prediction for any target:
m = 10^μ̂, 5–95 % interval μ̂ ± 1.645·√(τ̂² + se²). Baseline.

**B2: covariate model.** y = μ + β₁·log10(size_cutoff_cm / 2.5) + β₂·[non-HIC] + u_s.
Rows with unknown cut-off get the cut-off term set to 0 (i.e. 2.5 cm) with an added ±0.1 dex input variance.
If < 3 studies on either side of the income split, β₂ is dropped (B2 = cut-off only); if the cut-off range spans
< 0.5 dex, β₁ is dropped. If both are dropped, B2 is not identifiable and is reported as such.

**B3: category mix.** m = Σ_c p_c · m_c, with m_c the pooled (random-effects, log-space then back-transformed
with the arithmetic-mean correction exp(½σ²·ln10²)) category mean masses from studies that report mass and counts
per category, and p_c the item shares of the target. Applicable only to targets with a category breakdown;
others fall back to the selected of B1/B2. Attempted only if ≥ 4 studies give per-category mass and counts.

**Optional sensitivity B0-local (not eligible for selection).** Where the target observation's own study or site
has a measured surface item mass, use it. Reported beside the primary rule only.

## 4. Validation and selection (frozen)

- **Leave-one-study-out (LOSO)**: refit each family without study s, predict m̄ for each of s's rows, score in log10.
- Scores: MdAE = median |log10 m_pred − log10 m_obs| (dex), share within ×2 and ×3, mean signed error (bias),
  and 90 % interval coverage. Folds are studies; scores are first averaged within study, then medianed across
  studies (so a study with many rows does not dominate).
- B3 is scored on the studies that have categories, against B1/B2 on the **same** studies.
- **Selection rule:** B1 is the default. B2 replaces B1 only if its LOSO MdAE is lower by ≥ 0.05 dex and its
  within-×3 share is not lower. B3 replaces the B1/B2 winner for targets with categories under the same rule,
  evaluated on the category studies.
- If < 5 studies survive QC: B1 only, and the interval is widened to the min–max of study means.
- **Pass/fail:** if the selected family's LOSO MdAE > 0.5 dex (×3.2) the item-mass step is declared weak; > 1 dex
  means counts cannot test mass models (negative result reported, per brief §5).

## 5. Sub-rule P (plastic share of items, all-litter counts)

1. If the source reports the plastic share of counted items for that site/campaign, use it (e.g. 84 %, 45 %).
2. Else the pooled (random-effects, logit) plastic item share from reference rows that count all litter and
   plastic separately in surface water, validated LOSO with the same scores (in logit and in dex of share).
3. "Inorganic" or "anthropogenic" debris counts are treated as all litter.

## 6. Application to V3 (after freezing the selected family)

- Targets: primary rows with `quantity = items` and `match_status = ok` (agent pack). Delta, distributary and
  sub-resolution rows stay excluded (brief §7).
- `m_item` with 5–95 % range per row; `conversion_rule = B1|B2|B3 (+P)`; `mass_basis = converted`.
- Uncertainty: Monte Carlo over m_item (log-normal from the family's predictive distribution), P, and E's R_mass
  range; C's annualisation range is combined in the joint step with Workstream C.
- **Primary analysis:** newly recovered item rows only. **Secondary analysis (reported, not used to choose
  anything):** re-convert already-converted count-based rows whose item flux can be read from their source,
  with the same rule, to test whether the converted-vs-weighed offset is item mass.

## 7. Unblinding

The rule (family, parameters, P, intervals) is frozen and written to `B_final_rule.md` **before** any model
comparison. Only then are the V3 model re-tests run (together with Workstream C), with and without the recovered
observations, and with B1 instead of the selected family (red-team check). No parameter is revisited after.

## 8. What would count as a forking path (not allowed)

Changing families, covariates, inclusion rules or the selection rule after seeing reference data without logging
it here; dropping a study because it "looks off" without a pre-stated QC reason; per-observation item masses;
any use of model values.

## 9. Change log

- 2026-12-11: frozen as written, before collecting reference rows.
- 2026-12-11 14:10 UTC, addendum A1 (QC operationalisation, logged BEFORE any fit; reference values had been
  read while merging the agents' files, so this is disclosed as post-collection, pre-fit). Primary set =
  rows with derived=n, material=plastic, water sample (not bank, not depth_net), lower cut-off >= 0.5 cm or unknown.
  Pre-stated QC exclusions applied: (a) stormwater pipes / street catchpits are not river or canal water
  (Weideman 2020, Martinez 2023); (b) cut-off < 0.5 cm (Moore 2011 4.75 mm; Cordova 2023 4 mm mesh);
  (c) not a mean of the same items: mass of one sample divided by visual counts (asia_004/005), ratios of
  extrapolated densities (Moore 2011, Goncalves 2020); (d) internally inconsistent unit (Bali student report,
  0.027 vs 27 g); (e) a single category only (Segura beverage containers); (f) aggregate rows that sum site rows
  already included (Cordova 2019 total, Maclean 3-site total) and duplicate reports of the same items
  (van Emmerik 2019 n=3057 vs n=3022: keep 3022). "Mixed"-labelled barrier nets that catch floating litter
  from the top 1.5 m (Cordova nets, MRC traps, Hau River traps) are treated as surface barriers (section 1, item 2).
  Studies = study_key; the Rotterdam trap pool (Vriend 2020 / Schreyers 2024 Table C.4 / van Wijk 2023) is one study.
  The Hau River ebb sample has an ambiguous item count (403 vs 258): both agents' rows are kept and averaged in log.
  Income group: HIC = DEU, NLD, ESP; all others non-HIC (World Bank, sampling year). Gnann cut-off = 3.8 cm (trap
  grid diagonal, as in the agent pack). Unknown cut-offs: MRC pilot surveys (2020).
- 2026-12-11 19:45 UTC, addendum A2 (update round R1, written AFTER unblinding U3; disclosed). Motivation fixed
  before collecting: only 3 high-income studies, and 10+ known sources were inaccessible in round 1. Procedure:
  (1) new blind agents collect every accessible source meeting §1 + A1 QC, with no knowledge of the U3 results or
  of which direction would "help"; every eligible row is added whatever its value; (2) refit B1/B2/B3 with the
  same code, covariates and selection rule (§4) → rule **v2**; (3) v1 (frozen, d4384a9) stays on record and both
  are reported; v2 becomes the primary rule by default (more data), decided now, NOT by comparing model fits;
  (4) no QC criterion, covariate or threshold is changed in this round.
