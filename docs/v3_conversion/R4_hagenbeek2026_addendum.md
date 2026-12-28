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

# Results (2026-12-28, after the decisions above)

- Database: 219 -> 223 observations, 34 -> 35 sources, still 94 rivers and 35 countries. No existing row changed.
- Primary model test: **unchanged** (89 observations, 66 units, slope 1.028 [0.894, 1.190] in the U3 table).
- B4 converts to **4,390 t/yr** (5-95 % 275-70,100; sigma 0.73 dex). Same river, other campaigns: Mani 2026 708 t/yr
  as reported (942 with the visibility factor), van Calcar 2019 1,264 and 2,743 t/yr. Meijer 2021: 4,027 t/yr.
  The agreement with Meijer is within a very wide interval and is not evidence that the model is right here.
- Item sensitivity set, 85 -> 86 units:

| case | all units (86) | Pacific (25) |
|---|---|---|
| before (85 / 24 units) | 0.968 [0.839, 1.119] | 0.563 [0.024, 1.426] |
| **with Hagenbeek 2026** | **0.975 [0.840, 1.106]** | **0.588 [0.019, 1.532]** |
| tidal factor x 0.27 | 0.968 [0.837, 1.099] | 0.561 [0.006, 1.484] |
| net seaward transport of the campaign | 0.974 [0.840, 1.105] | 0.584 [0.017, 1.526] |
| without rubber | 0.973 [0.840, 1.102] | 0.581 [0.017, 1.521] |
| net and without rubber | 0.972 [0.839, 1.101] | 0.577 [0.017, 1.514] |

- Workstream W promotion thresholds: slope shift -0.053 (limit 0.05, still missed), excess trend -0.073 (limit 0.10,
  now met; it was -0.107). Not both are met, so the item set **stays a sensitivity**.
- Item mass refit (22 studies): B1 **16.0 g**, sigma 0.570 (v2: 17.1 g, 0.567); LOSO MdAE 0.47 dex (0.49). With rubber
  15.8 g. B1 is still selected, B3 still fails (this study was not added to B3). A change of -0.03 dex; v2 stays applied.
- Files: `workstreamB/r4_reference_hagenbeek2026.csv`, `workstreamB/B_fit_primary_r4_sensitivity.json`,
  `results/v3_U3_tobit_C3.md`.
- Net values assume the sampled daytime hours represent the tidal cycle; most counts were made on the falling tide.
