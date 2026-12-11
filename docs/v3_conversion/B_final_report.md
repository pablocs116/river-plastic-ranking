---
title: "Workstream B: final report (items -> mass), with the combined re-test U3"
date: 2026-12-11
rule: B_final_rule.md (frozen, commit d4384a9, before unblinding). U3 run by the Workstream C thread (commit a852bb4).
---

# Result in one paragraph

A pre-registered, model-blind rule converts visual item counts to mass with **17 g per visible plastic item**
(B1, 15 independent paired count+weight studies, leave-one-study-out error 0.49 dex ≈ ×3). With C (annualisation)
and E (×1.33 visibility), this adds **19 new item-count river units** to the model test. Against weighed
observations, the item-derived class offset is **−0.26 ± 0.28 dex** (formerly about −0.63 for converted values),
so it is **compatible with zero**. Item mass explains most of the old converted-vs-weighed gap. The uncertainty
per unit is large: σ ≈ 0.8 dex, and B contributes 0.62 of it.

# U3 (unblinded, after freezing)

| Quantity | Value |
|---|---|
| Median log10(obs/Meijer): weighed / item-derived / Stibora | −0.46 / −0.68 (−0.65 without lower bounds) / −1.13 |
| Class offset vs weighed (OLS): items / Stibora | −0.26 ± 0.28 (weighted −0.29) / −0.53 |
| Spearman, all units: without / with the item units; item units alone | 0.773 / 0.776; 0.60 |
| Paired, same outfall, items vs weighed (no model involved; 4 outfalls) | Saigon −0.75, Rhine −0.19, Ciliwung +1.35, Citarum −2.22; median −0.47 |

Sensitivities (median lr items / c_items / Spearman all): B2 −0.94 / −0.38 / 0.787; B1 without Cordova (9.4 g)
−0.94 / −0.52 / 0.772; C0 −0.87 / −0.20 / 0.785; E off −0.80 / −0.38 / 0.773. The conclusion (offset small and
not significant) holds in all of them.

# Secondary: Stibora 2026 rows (item-mass swap only, no E)

- ×factor_B1 (≈×10): Stibora median −1.13 → −0.26, c_stibora −0.53 → **+0.45 (overshoots the weighed class)**,
  Spearman 0.668.
- ×factor_B2_HIC (≈×2.5): median −0.87, c_stibora **−0.16**, Spearman 0.742.
- Reading: Stibora's ~1.7 g/item is too light, which explains a large part of their −1.1 dex offset. But 17 g is too
  heavy for European visual counts. That is consistent with B2's income effect (4.2 g HIC), which LOSO could not
  confirm with only 3 HIC studies. **The rule is not changed after unblinding** (prereg §7). The paper should
  report B1 as primary and B2 as the sensitivity, and flag HIC item mass as the main open question.

# Limits and next data

- Only 3 high-income surface studies with paired data (Cologne KRAKE, Rotterdam traps, Deba). 10 more paywalled or
  supplementary sources are listed in agents/*_log.md (priority: Blondel 2022 Table S2, de Lange 4TU dataset,
  Gasperi 2014 Seine booms, Tramoy 2022, Cowger 2022 OSF, Husrin 2022 Citarum, van Emmerik 2019 per-item data).
  Adding them requires a logged re-run under the same pre-registration, not a new rule.
- The Cordova Jakarta nets (5 cm mesh, about 170 g/item) pass QC but pull the mean up: 9.4 g without them.

# Update R1: rule v2 (17.1 g, σ 0.567 dex; 21 studies), U3 rerun

| Quantity | v1 | v2 |
|---|---|---|
| Median log10(obs/Meijer), items (all / no LB) | −0.68 / −0.65 | −0.68 / −0.64 |
| c_items vs weighed (OLS all; no LB) | −0.26 ± 0.28 | −0.26 ± 0.28; −0.71 ± 0.32 |
| Spearman all units, with items | 0.776 | 0.776 |
| B2 sensitivity: median items / c_items / Spearman | −0.94 / −0.38 / 0.787 | −0.67 / −0.29 / 0.780 |
| Stibora swap B1: c_stibora (all / no LB), Spearman | +0.45 / –, 0.668 | +0.45 / −0.04, 0.668 |
| Stibora swap B2-HIC: Stibora median, c_stibora, Spearman | −0.76, −0.16, 0.742 | −0.46 (= weighed median), +0.25, 0.699 |
| Same-outfall pairs, median items − weighed | −0.47 | −0.46 |

Reading: v2 leaves the primary result unchanged. The heavier HIC estimate in v2 removes most of the B2 penalty,
so the conclusion no longer depends on B1 vs B2. Caveat: without lower-bound units the item offset is
−0.71 ± 0.32 dex, so the "compatible with zero" reading holds only for the full set and should be reported with
both numbers. For Stibora, any item mass that fixes the level (×6–10) lowers rank agreement (0.77 → 0.67–0.70) and
the slope (0.86 → 0.58–0.63). Their offset is therefore not only item mass: it also involves how items/h are
annualised (24 × 365 on snapshot means). That part belongs to Workstream C.
Files: data/reference/v3/combined_U3_*_v2.csv (C thread).
