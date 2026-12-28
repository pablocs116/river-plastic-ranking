---
title: "Addendum R4: Hagenbeek et al. 2026 (Chao Phraya, Bangkok, 2025)"
date: 2026-12-28
status: decisions written before running the pipeline or refitting B
blind: NO. The author of this addendum had seen the Meijer value of the Chao Phraya outfall and the U3 results. Every choice below therefore follows an existing rule or precedent, named next to it.
---

# Source

Hagenbeek et al. (2026), iScience, 10.1016/j.isci.2026.116238; data 10.4121/f771da08-8143-4a4b-9ad6-c8e711812a63 (CC BY 4.0).
485 visual counts (5 min, 5 waypoints per bridge, 15 m track) from 4 Bangkok bridges, 16 days (4 per bridge),
2025-03-17 to 2025-04-26, daytime, flow direction recorded. Counts normalised by time and scaled to the river width.

# Decisions

1. **Value = as printed** (extraction rule): B1 1,114 and B4 20,025 items/h. B2 and B3 are not printed and are computed
   from the raw counts the same way (mean over days of the mean count rate x width / 15 m): 1,788 and 9,872 items/h.
   The same calculation gives 1,113 (B1) and 20,206 (B4), so the printed values are reproduced within 1 %.
   They are **gross** (landward + seaward) and follow the authors' plastic total, which includes rubber.
2. **Tides (C, component T):** flagged, not corrected in the primary rule. Precedent: van Calcar 2019 Chao Phraya.
3. **Unit:** one campaign, one outfall. The QC rule makes the most downstream bridge (B4, Krungthep) primary and the
   others `upstream_site`.
4. **Annualisation:** C3, design M2 (two calendar months). **Item mass:** B1 v2, 17.1 g, P = 1. **Visibility:** x 1.33.
5. **Item rows are not in the primary model test** (66 units); the new unit can only enter the item sensitivity set.
6. **Sensitivities, reported whatever they give:** the documented tidal factor x 0.27; the net transport of this
   campaign (seaward minus landward); plastic without rubber.
7. **Item mass (B).** The weighed subsample (650 plastic items without rubber, 2.516 kg, 3.87 g/item; with rubber
   895 items, 2.86 g) meets the A1 criteria (surface layer, >= 0.5 cm, same items counted and weighed). It is
   added to the reference set and B1/B2/B3 are refitted with unchanged code and selection rule. Because this round is not
   blind, **v2 (17.1 g) stays the applied rule** and the refit is reported as a sensitivity.
   Caveat: these items were trapped in water hyacinth and many are not visible from a bridge.
