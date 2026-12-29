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
