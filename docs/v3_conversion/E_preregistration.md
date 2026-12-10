---
title: "Workstream E: pre-registration of visibility-correction families (E0–E3)"
date: 2026-12-10
status: FROZEN 2026-12-10 10:42 CET (approved by Pablo in thread). Any later change is logged in §8 with both versions reported.
blind: written without access to Meijer 2021 / Lebreton 2017 values or any model column
---

# Workstream E: pre-registration

**Target quantity.** R = (depth- and width-integrated item flux) / (item flux visible at the surface), at the
same cross-section and period, in **items** of the same size class. The corrected visual flux is
F_total = F_visual × R. Item → mass is Workstream B and is applied separately (§6).

**Ground truth (the only data used for fitting).** `surface_depth_pairs.csv`: paired surface and depth-resolved
measurements at the same section (literature + V3 internal pairs measured in items). Never: residuals against
any model, any model value, or a visual-vs-net contrast where one side has been converted from items to mass.

## 1. Inputs per section (pairs) and per visual unit (application)

| Input | Source | Uncertainty carried |
|---|---|---|
| Q (discharge during sampling; long-term mean for annual units) | reported in paper; else HydroRIVERS `DIS_AV_CMS` at `site_HYRIV_ID` | ±0.2 dex if not reported |
| h (mean depth) | reported cross-section; else hydraulic geometry h = 0.27·Q^0.39 (global at-a-station/downstream fit, to be cited and frozen with its scatter) | ±0.25 dex (geometry scatter) |
| S (energy slope) | MERIT slope (`derive_merit_slope_from_elv.py`), reach-averaged over ≥10 km; floor 1·10⁻⁵ | ±0.3 dex |
| u* = √(g·h·S) | derived | propagated by Monte Carlo |
| item size l_max, l⊥ | fixed reference item 10 × 5 cm (median of reported macro items, to be checked against pair studies), or category mix (E3) | sensitivity 5–20 cm |
| layer seen | visual / camera = surfaced items (Valero "surfaced"); surface net = reported net depth | recorded per pair |

## 2. Families (written before fitting)

**E0: constant.** log10 R = μ₀. One parameter. Baseline.

**E1: log-linear in shear velocity.** log10 R = μ₀ + μ₁·log10(u*/0.05 m s⁻¹). Two parameters. (u* is chosen over
Q because both lab studies identify u* as the control; Q-based E1q is reported as a secondary sensitivity only, not
eligible for selection.)

**E2a: physical, zero free parameters (pure prediction).**
R = 1 / E_w[ C_surf(β, Γ) ], with Valero et al. 2022 Eq. 11:
C_surf = [1 + 6.66·exp(−β/0.64)·exp(−Γ/2.37)]⁻¹, β = w/(0.41·u*), Γ = (8σ/(ρ·u*²))·(l_max+l⊥)/(l_max·l⊥),
σ = 0.072 N m⁻¹. w ~ log-normal with median 0.01 m s⁻¹ and 5–95 % range 0.001–0.035 m s⁻¹ (Kuizenga 2022,
Waldschläger 2020). β and Γ clipped to the validity range; the share of units outside it is reported.
Nothing is fitted; E2a is scored on the pairs as an out-of-sample prediction.

**E2b: physical, two parameters.** As E2a, plus a non-buoyant fraction φ that is never visible:
R = 1 / [(1−φ)·E_w[C_surf]] , with free parameters (median log w, φ). Motivated by near-bed maxima
(Vriend 2023, Pessenlehner 2024). Spread of log w fixed at the E2a value.

**E3 (optional, only where pairs report categories).** E2b with category-specific w (foils, bottles/rigid,
foams, textiles) and the category mix of each visual unit. Attempted only if ≥ 4 pair rivers report categories.

Illustration of E2a before any data (10×5 cm item; not a fit):

| h (m) | S | u* (m/s) | R at w = 0.3 / 1 / 3 cm/s |
|---|---|---|---|
| 1 | 1e-3 | 0.099 | 3.8 / 3.2 / 2.0 |
| 1.5 | 5e-4 | 0.086 | 3.2 / 2.6 / 1.7 |
| 3 | 2e-4 | 0.077 | 2.7 / 2.2 / 1.4 |
| 5 | 1e-4 | 0.070 | 2.3 / 1.9 / 1.3 |
| 8 | 5e-5 | 0.063 | 1.9 / 1.6 / 1.2 |
| 15 | 3e-5 | 0.066 | 2.1 / 1.7 / 1.2 |

Note: in this parameterisation R is driven by u*, not by depth alone, and small steep rivers can have *larger*
R than deep lowland rivers. That is a falsifiable prediction.

## 3. Validation and selection

- Leave-one-river-out over the pairs (a river with several sections or days is one fold).
- Scores: median |log10 R_pred − log10 R_obs| (MdAE, dex), share within ×2 and ×3, and bias (mean signed error).
- **Selection rule (frozen):** E0 is the default. A family replaces E0 only if its held-out MdAE is lower by
  ≥ 0.05 dex **and** its within-×3 share is not lower. Among those, the one with fewer free parameters wins ties
  within 0.02 dex. E2a is eligible like the others.
- If fewer than 4 pair rivers survive QC, only E0 and E2a are evaluated; E1/E2b are reported as not identifiable.
- Uncertainty of the chosen rule: parameter posterior (or bootstrap over rivers) + input Monte Carlo, reported as
  5–95 % of R per unit.

## 4. Pair QC (decided now)

Include a pair only if: same section (≤ 2 km) and overlapping period (same day for discrete surveys, same month
for series); both sides in items; size cut-off of both sides reported (pairs with cut-offs differing by > ×2 are
flagged and excluded from the main fit); depth-resolved side covers ≥ 50 % of depth or gives a profile that can be
integrated. Tidal and delta sites: kept as a sensitivity, excluded from the main fit.

## 5. Application

- Applied identically to every `method_class ∈ {surface_visual, camera}` unit; never to nets, traps or devices.
- A unit already reported as a surface-net flux is out of scope.
- Corrected rows keep `mass_basis='converted'` and get `visibility_rule` = `E0|E1|E2a|E2b|E3` + version.
- The uncorrected analysis is always reported alongside.

## 6. Combination with Workstream B (no double counting)

- B estimates item mass m (g/item) from count–weight pairs; E estimates R from surface–depth pairs in items.
  Disjoint ground truth.
- Visual mass flux = items_visual × R × m. B must not include any visibility factor (the conventional ×1.5).
- Known dependency: submerged items may be larger or heavier than surfaced ones (Blondel 2022: items > 25 mm more
  abundant in suspension). If pair studies report mass by layer, the ratio R_mass/R_items is reported as a
  sensitivity term; it is not fitted into either rule.
- Uncertainties combined by Monte Carlo assuming independence; the correlation is stated as a limitation.

## 7. What is not allowed

- Fitting anything to visual-unit residuals against Meijer, Lebreton or any model.
- Changing the families, inputs, selection rule or QC after looking at pair data without logging the change and
  reporting both versions.
- Per-river tweaks.

## 8. Change log

- 2026-12-10: frozen as written. No pair ratio computed before this point (Oswald 2025 files opened for structure only).
- 2026-12-10 11:05 CET, addendum A1 (written after opening the Oswald 2025 files for column names and net depths only, before computing any ratio):
  Multi-net profiles (Oswald 2025 larvae net: one vertical near the bank, nets centred at ~0.5–1.5 m, ~1.5–3 m and ~2.4–4.8 m)
  do not measure the visible flux directly. R_visual is therefore decomposed as
  R_visual = R_net × R_surf, where
  R_net = ∫₀^h c(z) u(z) dz / (c_top · u_top · d_top) is the depth-integrated item flux over the flux in the top net's layer,
  and R_surf = (flux in the top layer) / (surfaced flux) comes from Valero 2022 (E2a) and is not fitted.
  Integration: piecewise constant per net, each net representing the layer between midpoints of adjacent net depths, top
  net from the surface, bottom net to the bed. Velocity: log-law profile with u* from h and S (u(z) ∝ ln(z/z0), z0 = 0.01 m);
  uniform velocity as a sensitivity. d_top = net opening height from the paper (if unavailable: 0.5 m, sensitivity 0.3–1.0 m).
  h (local depth): from the paper; if unavailable, bottom-net depth + 0.5 m, sensitivity ±1 m.
  Macro and meso reported separately; macro (> 2.5 cm) is the main target, meso a sensitivity.
  Pairs from one bank vertical are flagged `single_vertical` (lateral distribution unknown).
- 2026-12-10 11:20 CET, addendum A2 (after computing R_net for Oswald 2025; no model values involved):
  Paper facts used: larvae nets have a 1 m circular opening; surface net at the waterline; bottom net "slightly above the
  riverbed"; the dataset column `Waterdiepte [m]` is the net centre depth. So d_top = 1 m and h = bottom-net centre + 0.5 m
  (sensitivity ±1 m), as in A1.
  Correction to A1: Valero 2022 gives surfaced/total, not surfaced/top-1-m, so R_net × (1/C_surf) would double count.
  Oswald pairs therefore enter `surface_depth_pairs.csv` as **lower bounds** on R_visual (R_visual ≥ R_net, because a
  visual observer sees at most the top-layer flux). They are used (i) to test E2a, which must predict R ≥ R_net, and
  (ii) as left-censored observations in the E0/E1 fits (Tobit-style likelihood), not as point values.
  Measured per-net flow-meter velocities exist in the dataset; they are a sensitivity to the log-law profile, not the
  primary choice (A1 stands).
- 2026-12-10 11:45 CET, change C1 (logged; both versions will be reported). Trigger: Schreyers et al. 2024 (Water Res.
  259:121786) report for the Waal/IJssel channel that suspended plastic is ~96 % of macroplastic **items** but only
  30–37 % of **mass** (mean item mass: surface 7.1 g, suspended 0.1 g). So R_items ≈ 25 while R_mass ≈ 1.4–1.6.
  §6 treated R_mass/R_items as a sensitivity term; with a ~15× gap it is first order. Change: E estimates **two targets**,
  R_items (as pre-registered) and R_mass (same families, fitted on pairs that report mass by layer). The visual units in
  V3 that are reported or converted as mass use R_mass as the primary correction; R_items × m_item(B) is reported as the
  alternative. Families, inputs, selection rule and QC are unchanged.
- 2026-12-10 15:50 CET, change C2 (logged). Schreyers 2024 supplementary Tables C7–C8 give the Waal and IJssel
  sections separately, and show that their "surface" compartment is **visual bridge counts** (so R is R_visual, not a
  bound). Under §3 (one fold per river), they enter as two rivers. E0 refit on three mass pair rivers
  (Waal 1.57, IJssel 1.50, Mekong 1.004): **E0_mass_v2 = 1.33**, 5–95 % range kept at 1.00–1.60; leave-one-river-out
  MdAE 0.107 dex, 3/3 within ×2. v1 (1.23) and v2 differ by 0.035 dex; both are reported. Caveat: Waal and IJssel share
  the same suspended item-mass statistic (0.1 g, Tolkamer), so they are not fully independent.
