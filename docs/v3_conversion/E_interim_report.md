---
title: "Workstream E: interim result (2026-12-10)"
status: interim; pairs all from Dutch Rhine/Meuse rivers; no model values used
---

# Workstream E: interim result

**Question:** how much of the visual-count offset can the submerged load explain, and does it depend on hydraulics?

## Pairs so far (`data/reference/v3/surface_depth_pairs.csv`, 36 rows)

| Source | River(s) | Quantity | R (total / top layer or surface) | Type |
|---|---|---|---|---|
| Oswald 2025, 14 days | Rhine (Boven-Rijn), Waal, IJssel | items, macro > 2.5 cm | median 3.1 (IQR 2.2–3.9; 2.0–9.0) vs top 1 m | lower bound on R_visual |
| Vriend 2023, 16 day × bank | Rhine, Lobith | items, meso+macro | median 5.6 (IQR 4.8–7.2), h assumed 6 m (4.5–7.5 → ×0.75–1.25) | lower bound |
| van Batenburg 2025 (Deltares) | Meuse, 3 sites | items | 1.2 at u* 2.9–3.0 cm/s; 2.3–4.5 at u* > 3.3 cm/s | lower bound |
| Schreyers 2024 | Waal + IJssel channel | **items** | ≈ 25 (96 % suspended) | point, not simultaneous |
| Schreyers 2024 | Waal + IJssel channel | **mass** | **1.43–1.59** (63–70 % of mass floats) | point, not simultaneous |
| Haberstroh 2021 | Mekong/Tonle Sap/Bassac, Phnom Penh (10–19 m deep, 1.05–1.2 m/s) | **mass** | **1.004** (99.6 % of mass floating) | point; mostly microplastic by count |

## Findings

1. **In items, the hidden share is large.** Every depth-resolved pair gives R ≥ 3–6 relative to the top metre, and the
   one surface-layer pair gives ≈ 25. A visual count of items misses most items.
2. **In mass, it is small.** Submerged items are light fragments and films (0.1 g vs 7.1 g per item at the surface,
   Schreyers 2024). The only mass pair gives R_mass ≈ 1.5 (≈ 0.18 dex). The current convention (×1.5, also used by
   Gnann 2026) is consistent with it. Haberstroh 2021 adds a deep, fast tropical river: 99.6 % of mass at the surface
   (R_mass ≈ 1.0). So even in a large turbulent river the hidden **mass** is small.
3. **Hydraulic dependence is real but not yet identifiable from field pairs.** The Meuse pairs show the predicted switch
   (R ≈ 1.2 below u* ≈ 3.3 cm/s, 2–5 above). All other pairs are Dutch lowland rivers with u* ≈ 5–8 cm/s, so E1/E2b
   cannot be fitted with leave-one-river-out. Per the pre-registration, only E0 and E2a are evaluated.
4. **E2a (Valero 2022, no free parameters) fails for items:** it predicts R = 1.0–2.0 at these sites (10×5 cm item;
   1.0–1.35 for 5×2.5 cm), below every measured lower bound. It is in the right range for **mass** (≈ 1.4–2.0), which
   fits finding 2: the flume items that stay surfaced are the larger ones that carry the mass.

## Implication for the visual-count offset (no model values used here)

V3 visual units are reported or converted as **mass**. If R_mass ≈ 1.5 generalises, the submerged load explains
≈ 0.2 dex of the 0.74–1.15 dex visual offset reported by the red team. Most of the offset must then come from item mass
(Workstream B: the item mass used for surfaced items matters, 7 g vs 24 g vs 5 g in different studies), time and width
coverage (C), and selection. This is a provisional answer to the user's hypothesis: the direction is right, the size in
mass terms is small, unless large turbulent rivers (not yet in the pairs) behave very differently.

## What would settle it (the collaboration case)

- Mass-resolved surface vs depth-integrated sampling on large, turbulent, non-European rivers (u* > 8 cm/s), with
  simultaneous visual counts at the same bridge. None exist in the pairs today.
- In particular: depth-resolved nets at a site where The Ocean Cleanup already runs visual or camera monitoring.

## Source checks (full texts, 2026-12-10 15:40)

- Schreyers 2024 confirmed: 96 % of items suspended, 63–70 % of mass floating, 7.1 vs 0.1 g/item. Caveats stated by the
  authors: suspended nets sample a small area (extrapolation ×231–866) and may miss large heavy items; suspended data
  mostly at low discharge; some masses converted from items (their Appendix B). So R_mass = 1.5 may be an underestimate.
- Haberstroh 2021 confirmed: 99.6 % of mass floating; surface 3–5 orders of magnitude higher mass concentration than most
  subsurface samples; full-width surface net at 0.2 m; 65 % of particles < 1 mm, 6 % > 5 mm. Dominated by small sizes,
  so it is a weak test for macroplastic mass.
- Supplementary Tables C7–C8 (Schreyers): Waal R_items 27.7, R_mass 1.57; IJssel R_items 26.3, R_mass 1.50. The surface
  side is visual bridge counts, so these are direct R_visual pairs. Rule updated to **E0_mass_v2 = ×1.33** (change C2).
- Net effect: the rule stays a constant (E0). The upper uncertainty bound (1.6) is the parameter most exposed to these
  caveats; the main need is mass-by-layer data with large nets at high discharge.

## Chosen rule (per the frozen selection rule: < 4 pair rivers → E0 only)

**E0_mass_v1:** R_mass = 1.23 (geometric mean of 1.50 and 1.004), 5–95 % range 1.00–1.60.
Leave-one-river-out error 0.17 dex (n = 2, so this is indicative only). Applied by
`scripts/v3_visibility_correction.py` to every `surface_visual` and `camera` row (120 rows, 38 currently usable),
as new `*_vis` columns plus `visibility_rule`; uncorrected columns kept. R_items (≈ 25, lower bounds 3–8) is reported
but not applied, because V3 visual units are mass.

**Answer to the question:** the submerged load explains about **0.1 dex (0.0–0.2)** of the visual-count offset in
mass terms, with no detectable hydraulic dependence in mass. The rest of the offset has other causes (B, C, selection).

## Next steps

- Search non-Dutch pairs (Saigon vertical profiles, Haberstroh 2021 Mekong, Danube multi-point mass by depth).
- Fit E0 for R_items (censored) and R_mass; propagate to visual units as a constant with uncertainty.
- Hand to B: visual counts need the **surfaced-item** mass, not the all-items mean.
