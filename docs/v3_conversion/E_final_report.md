---
title: "Workstream E: one-page answer"
date: 2026-12-10
---
# How much of the visual-count offset is the submerged load?

**About 0.1 dex of roughly 1.2 dex: about 10 % (7 % with v1, 10 % with v2).**

- Paired surface/depth data (Oswald 2025, Vriend 2023, Schreyers 2024, Deltares Meuse 2025, Haberstroh 2021; 38 rows,
  `data/reference/v3/surface_depth_pairs.csv`) show that most submerged plastic consists of **light items**. In items the
  hidden share is large (R ≈ 3–25), but in mass it is small: R_mass = 1.57 (Waal), 1.50 (IJssel) and 1.004 (Mekong, 10–19 m deep,
  1.1 m/s).
- Rule **E0_mass_v2**: ×1.33 (5–95 % 1.0–1.6; change C2, v1 ×1.23 kept for comparison) on surface-visual and camera
  units only. No hydraulic dependence is identifiable in mass; the lab-based Valero 2022 function underpredicts item R.
- Model re-test on the committed post-Workstream-A database (Meijer 66 units, Lebreton 65; 38 / 37 surface-count
  units; uncorrected → E0_mass_v1 → E0_mass_v2; `results/v3_visibility_comparison.md`, 95 % CIs there):

| | Meijer | Lebreton |
|---|---|---|
| visual offset, joint (free slope) | −1.22 → −1.13 → −1.09 dex | −1.28 → −1.19 → −1.15 dex |
| visual offset, slope 1 | −1.01 → −0.92 → −0.89 dex | −0.40 → −0.31 → −0.27 dex |
| pooled slope | 1.02 → 1.00 → 0.99 | 0.57 → 0.56 → 0.56 |
| Spearman, all units | 0.772 → 0.773 → 0.772 | 0.732 → 0.733 → 0.731 |
| rank concordance (within campaign) | unchanged | unchanged |

  The correction moves the visual offset by exactly log10 R (+0.090 dex for v1, +0.124 for v2); the joint slope and
  within-campaign ranks cannot change under a constant factor.

- **Conclusion:** the visibility hypothesis has the right direction but explains little in mass. The remaining ~1.1 dex (0.9 at slope 1)
  visual offset has other causes: item mass for surfaced items (B), time and width coverage (C), or selection, since the
  RIMMEL rivers are small and European.
- **What would settle it:** simultaneous visual counts and depth-integrated mass sampling on a large, turbulent
  non-European river. That measurement is concrete and could be proposed to The Ocean Cleanup.
- Reproduce: `.river-env/bin/python scripts/v3_visibility_compare.py` (default: v1 and v2 side by side). The analysis
  stays uncorrected by default; `V3_VISIBILITY=E0_mass_v2` runs any V3 script corrected, writing `*_vis_<rule>.csv`.
