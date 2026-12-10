---
title: "Workstream E: literature review (surface-visible vs total river macroplastic)"
date: 2026-12-10
status: first pass; numbers to be extracted from full texts / datasets in step 2
blind: no Meijer 2021 / Lebreton 2017 values consulted or recorded
---

# Workstream E: literature review

Question: what fraction of the macroplastic load in a river is visible at the surface (what a bridge observer
or camera counts), and does that fraction depend on river hydraulics in a predictable way?

## 1. Physics (laboratory)

| Source | What it gives E | Key numbers |
|---|---|---|
| Valero, Belay, Moreno-Rodenas, Kramer, Franca 2022, *Water Res.* 226:119078, doi:10.1016/j.watres.2022.119078 | A **ready, model-independent function for the surfaced fraction**, i.e. what a visual count sees. Two numbers: Rouse β = w/(κu*) and a surface-tension number Γ = (8σ/(ρu*²))·(l_max+l⊥)/(l_max·l⊥). | Surfaced fraction C_surf = [1 + 6.66·exp(−β/0.64)·exp(−Γ/2.37)]⁻¹, valid 0.2<β<11.7, 2.5<Γ<75. Surface-only counting biased −52 % on average (Str. A), −36 % if observers also see ~20 % of depth (Str. B); up to −90 % at β<1. Flume, ~3,400 tracked items, 5 discharges. |
| van Batenburg et al. 2025, EGU25-18928; van Batenburg 2025 Deltares report 11209190-023 "Plastics in the water column" | Flume (bags, foils, cups, spheres; PP/HDPE) + Meuse field nets + ADCP. | Transition from surface-dominated to submerged between **u* ≈ 2.2 and 3.3 cm/s**. Above 3.3 cm/s the upper net held 22–43 % of items → **R ≈ 2.3–4.5**; "surface-only could underestimate by up to ×6". Submerged transport significant above ~0.7 m/s depth-averaged velocity (Meuse). Rouse profile holds for items < ~2 cm; large flexible items mix more uniformly. |
| Kuizenga, van Emmerik, Waldschläger, Kooi 2022, *ACS ES&T Water*, doi:10.1021/acsestwater.1c00467 | Rise velocities of foils (the dominant item class by count). | PE foils 0.0001–0.004 m/s; PP foils 0.002–0.006 m/s; PET foils sink. |
| Waldschläger et al. 2020 (cited in Kuizenga 2022) | Rise velocities, mixed weathered particles. | 0.0016–0.035 m/s. |

**Implication.** Typical river shear velocities (u* = √(g·h·S) ≈ 3–10 cm/s) and macroplastic rise velocities
(0.1–3 cm/s) give β ≈ 0.05–1, i.e. the regime where a large share of buoyant items is suspended. A first,
un-fitted illustration with the Valero function (10×5 cm item) gives R = 1/C_surf ≈ 1.2–3.8 over
h = 1–15 m, S = 3·10⁻⁵–10⁻³, w = 0.3–3 cm/s (table in `E_preregistration.md`). Several inputs (Γ near the lower
validity bound, flume vs field) are extrapolated, so this is a prior, not a result.

## 2. Field: paired surface vs depth sampling at the same section

| Source | River / section | Design | What it says about R = total / surface |
|---|---|---|---|
| Oswald, Ragas, Schoor, Collas 2025, *Water Res.* 269:122768, doi:10.1016/j.watres.2024.122768; **open dataset** DANS doi:10.17026/PT/MIUI6Q | Rhine, Waal, IJssel (NL) | Surface, middle, bottom nets (larvae net and trawl), daily | Concentration ratio (depth/surface) for macroplastic: middle 0.38–2.2, bottom 0.36–5.7 (larvae net); trawl 0.82–1.30. A depth/surface ratio near 1 means R ≫ 1 once integrated over depth, because the surface layer is a thin slice. **Best candidate for pairs (raw data public).** |
| Vriend, Schoor, Rus, Oswald, Collas 2023, *Sci. Total Environ.*, PubMed 37482357 | Rhine at Lobith (NL border) | Trawl nets at surface, middle, bottom over a range of discharges | Water-column concentration rises with discharge. **At low discharge concentrations are highest near the bed**; at high discharge no difference between depths. A near-bed maximum at low flow is not a buoyant Rouse profile: it points to a negatively buoyant / bed-load population. |
| Blondel & Buschman 2022, *Front. Environ. Sci.* 10:861457, doi:10.3389/fenvs.2022.861457 | Nieuwe Maas (tidal Rhine branch, Rotterdam), 8–10 m deep | 28 surveys, surface (0–0.3 m), 2.5 m and 5 m nets | "More plastic in the two lower nets than in the surface net"; total transport "dominated by suspension"; items > 25 mm more abundant in suspension. Tidal, so out of scope for the visual units but useful as an upper anchor. |
| Pessenlehner, Gmeiner, Habersack, Liedermann 2024, *Front. Earth Sci.* 12:1426158, doi:10.3389/feart.2024.1426158 | Austrian Danube, Aschach (impounded, ~8 m) and Hainburg (free-flowing, 2.5–7 m) | Multi-point multi-depth nets, 5–7 verticals | Surface nets highest at low/mean flow (strong stratification at the impounded site); at high flow max concentrations near the bed; less stratified at the faster free-flowing site. Mostly micro/meso (< 5 mm + small macro), so a size-class caveat applies. Qualitatively supports R increasing with u*. |
| Haberstroh et al. 2021, *Environ. Res. Lett.*, doi:10.1088/1748-9326/ac2198 | Mekong confluence, Phnom Penh | Depth profiles | When surface concentrations peaked, subsurface ones were up to ~2,000× lower; in other cases the maximum was below the surface. Large temporal variability; the site is excluded in V3 (delta/confluence) but the pair is usable for R. |
| van Emmerik et al. 2023, *Front. Environ. Sci.* 11:1173946 | Mekong (KHM) | Visual counts (dry) vs nets (wet), not simultaneous | Not a pair. Estimates visual counts miss 10–40 % of items (size 0.5–5 cm), i.e. a size-cut-off effect (Workstream C), separate from depth. |
| Gnann et al. 2026, doi:10.1038/s44458-025-00007-5 | Rhine, Cologne (KRAKE trap, top ~0.8 m) | One trap, 16 months | **Assumes** a vertical factor 1.5 (tested 1–2) from Dutch studies. Not ground truth for E; cite as the current practice. Its item and weight data belong to Workstream B. |

## 3. What the literature implies for the design

1. **R is not one number.** Lab and field agree that the surfaced share falls once u* passes ~2–3 cm/s and
   depends on item size and rise velocity. That is the case for E1/E2 over E0.
2. **Two populations, not one.** Vriend 2023 and Pessenlehner 2024 show near-bed maxima at some flows. A
   buoyant Rouse model alone cannot produce those. E2 must allow a non-buoyant fraction (pre-registered below).
3. **Count in items, not mass.** Item mass is Workstream B. R must be estimated on item counts in the same size
   class so the two corrections can be multiplied without double counting.
4. **Layer thickness matters.** A "surface net" samples 0.2–0.5 m; a bridge observer sees only items at or just
   below the surface. Pairs must record the surface layer thickness, and R_visual ≥ R_surface-net.
5. **Typical magnitude.** Lab and Meuse field evidence point to R ≈ 2–6 for lowland rivers at moderate flow,
   with larger values possible at high flow or in deep channels. That is the prior range, to be confirmed on pairs.

## 4. To do next (step 2: assemble `surface_depth_pairs.csv`)

- Download the Oswald 2025 DANS dataset; integrate the three-net profiles over depth with the reported depth and
  velocity → R per day, with u* from depth and slope.
- Extract per-survey tables from Blondel 2022, Vriend 2023, Pessenlehner 2024 and Haberstroh 2021 (supplements).
- V3 internal pairs (Saigon, Danube, Rhine): recompute the contrast **in items** where both sides report items;
  where one side is only mass, flag the pair as B-contaminated and exclude it from fitting E.
- Search further: Broere et al. 2021 (echo-sounding, Saigon), Schreyers et al. (Saigon vertical), Lotcheris et
  al. 2024, Liedermann et al. 2018 (Danube multi-point method), any camera vs net comparison at one bridge.
