---
title: "Addendum R5: ISPRA 2024 (12 Italian rivers, June 2022 - May 2023)"
date: 2026-12-29
status: decisions written before running the matching, the pipeline or the fit
blind: PARTLY. The author had seen the Meijer values of the Magra, Tiber and Po outfalls (already in the database) and the U3 results, not those of the other rivers. Every choice below follows an existing rule or precedent, named next to it.
---

# Source

Arcangeli, Crosti, Dodaro, Manghi, Manghi, Santini, Silvestri & Squitieri (2024), Macro-rifiuti galleggianti nei fiumi,
Quaderni ISPRA - Ricerca marina 19/2024, ISBN 978-88-448-1225-6. Reproduction authorised citing the source; ISPRA confirmed
by email (2026-12-28) that the published data can be used freely. Visual counts (adapted RIMMEL protocol), at least 5
sessions of >= 90 min per meteorological season, all litter > 2.5 cm, annual mean +/- SE in items/h, already scaled by the
authors to the full river width. Values are printed in the river figures (pp. 20-43), read by eye.

# Decisions

1. **Value = as printed** (extraction rule), all litter. **Plastic share P = the share printed for each river** (sub-rule P,
   precedent Pogojeva 2023), from the material chart. Two charts differ from the text by about 1 point (Ombrone 80.9 / 80.0 %,
   Simeto 41.2 / 42.2 %): the chart is used.
2. **Tiber: excluded.** The site is the Fiumicino canal, the minor distributary (precedent: `vancalcar2019_tiber_fiumicino`).
3. **Po: excluded from the test.** Porto Tolle is inside the multi-mouth Po delta (precedents: Can Tho, Rhine delta). Kept in
   the database. Reported as a sensitivity: Po included with the default match.
4. **Width:** already scaled by the source, no change (C, component W). Caveat: strips started at one bank and the report says
   > 75 % of items pass near the bank, so wide rivers (Magra, Reno, Adige, Po) may be overestimated.
5. **Annualisation:** `full_year`, no correction. **Item mass:** B1 v2, 17.1 g. **Visibility:** x 1.33.
6. **Tides:** Magra and Reno flagged (the source names tidal influence there), not corrected in the primary rule.
7. **Units:** one campaign (`ispra2024`), one unit per outfall. The Magra also has a Stibora 2026 unit (RIMMEL 2016-17): another
   campaign, so a separate unit, as for other rivers with several campaigns.
8. **Site matching:** default snap. An override is allowed only when the snapped reach is not the named river, decided on
   catchment area against the area printed in the source, never on the Meijer value.
9. **Item rows are not in the primary model test** (66 units); they can only enter the item sensitivity set.
10. **Sensitivities, reported whatever they give:** Po included; tidal factor x 0.27 on Magra and Reno; sampling SE added to the
    unit sigma; without the four wide rivers' share (Magra, Reno, Adige); item mass B2 (10.8 g for high-income countries).

# Results (2026-12-29, after the decisions above)

- Database: 223 -> 235 observations, 35 -> 36 sources, 94 -> 103 rivers, still 35 countries. No existing row changed.
- Site matching: 9 of the 10 test rivers snap to the named river by default, with areas close to those printed in the source.
  The Adige was flagged because the Po is within 15 km; its snapped reach is the Adige (14,324 km2), so the default was
  confirmed (decision 8). The Neto site is upstream of the outlet (81 % of the basin).
- Primary model test: **unchanged** (89 observations, 66 units, slope 1.028 [0.894, 1.190] in the U3 table).
- Converted flux (t/yr): Sarno 12.1, Magra 1.91, Reno 1.51, Adige 1.10, Misa 0.80, Pescara 0.55, Ombrone 0.29, Simeto 0.28,
  Agri 0.16, Neto 0.10 (sigma 0.59 dex each). Not tested: Tiber (Fiumicino canal) 10.1, Po (Porto Tolle) 6.3.
- Magra, same outfall, no model involved: 1.91 t/yr here against 0.64 t/yr in Stibora 2026 (RIMMEL 2016-17), a factor 3.
- The ISPRA units sit at the level of the 66-unit fit (median residual +0.05 dex).
- Item sensitivity set, 86 -> 96 units (all 10 new units drain to the Mediterranean, "Atlantic" in the basin split):

| case | n | slope, all units | shift against the 66 units (limit 0.05) | excess trend (limit 0.10) |
|---|---|---|---|---|
| before | 86 | 0.975 [0.840, 1.106] | -0.053 | -0.073 |
| **with ISPRA 2024** | 96 | **0.978 [0.857, 1.094]** | **-0.0502** | +0.044 |
| Po included (default match) | 97 | 0.974 [0.851, 1.090] | -0.054 | +0.035 |
| tidal factor x 0.27 on Magra and Reno | 96 | 0.986 [0.866, 1.100] | -0.042 | +0.066 |
| sampling SE added to sigma | 96 | 0.978 [0.856, 1.094] | -0.0503 | +0.044 |
| without Magra, Reno and Adige | 93 | 0.979 [0.865, 1.097] | -0.0499 | +0.038 |
| item mass B2 (10.8 g) for the ISPRA rows only | 96 | 0.996 [0.877, 1.113] | -0.032 | +0.093 |
| item mass B2 for all item rows | 96 | 0.999 [0.880, 1.115] | -0.030 | +0.103 |
| without the Sarno (added after seeing the results) | 95 | 0.982 [0.872, 1.089] | -0.047 | +0.053 |

- Atlantic basin split: 0.855 -> 0.861 [0.655, 1.083] (66 units). Pacific unchanged, 0.588.
- Workstream W promotion thresholds: the trend is met, the slope shift is **missed by 0.0002**. The threshold is not moved and
  the variants that would meet it were not the primary rule, so the item set **stays a sensitivity**.
- Not done: the maps and the figures of the paper were not regenerated.
- Files: `data/reference/v3/item_rows_harmonised.csv`, `results/v3_U3_tobit_C3.md`.
