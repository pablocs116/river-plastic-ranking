---
title: "Workstream W: does step C flatten the U3 slope? Result"
date: 2026-12-12
prereg: docs/v3_conversion/workstreamW/W_preregistration.md (SHA-256 d9dae453...ccadd43, frozen before any computation)
---

# Part 1. Model-free result (written before the unblinding of section 5)

Script `scripts/v3_W_width_annualisation.py --stage blind` -> `W_blind_units.csv`, `W_blind_slopes.csv`.
19 item units, x = log10(Q/100) (Q from Workstream S, 0.05 to 1.2 decades above 100 m3/s).

| quantity | slope per decade of Q | 90 % CI | mean over units |
|---|---|---|---|
| e_A (C1 expected error: design bias + ERA5 factor) | -0.035 | [-0.19, +0.12] | -0.25 |
| e_W, w_obs 15 m (worst-case van Calcar under-count) | -0.068 | [-0.14, +0.00] | -0.10 |
| e_W, w_obs 30 m | -0.013 | [-0.03, +0.01] | -0.01 |
| e_A + e_W15 | **-0.101** | [-0.28, +0.08] | -0.35 |

Decision by the frozen section 3:
- e_A + e_W15 = -0.101 dex/decade: the "can explain" threshold (<= -0.10) is met, by 0.001, and only with the
  worst-case width assumption. With w_obs = 30 m the sum is about -0.05 and the threshold is not met.
- H_A is **not** a candidate (-0.035 > -0.05): short campaigns are not concentrated on the large rivers. C1 makes the
  item units low on average (-0.25 dex: mostly the D1 bias, e.g. Kuizenga Rhine D1 and Jia Saigon D1) but not with a
  size trend. So R_A is not proposed as primary.
- H_W is a candidate (-0.068 <= -0.05) only under the 15 m track. It acts on van Calcar's mid-size rivers (Pahang x3.0,
  Saigon x2.2, Kuantan x2.1, Chao Phraya x1.9, Seine x1.9) and is not adoptable without source evidence.

# Part 2. Unblinded U3 Tobit (prereg section 5)

`scripts/v3_W_width_annualisation.py --stage unblind` -> `results/v3_W_width_annualisation.md/.csv`. The primary row
reproduces results/v3_U3_tobit_review.md (0.936, excess trend -0.187).

| rule | slope without items (n=66) | slope with items (n=85) | shift | items-only | median item residual | excess trend |
|---|---|---|---|---|---|---|
| primary (C1) | 1.028 [0.89, 1.19] | 0.936 [0.80, 1.09] | -0.092 | 0.46 | -0.16 | -0.187 |
| R_A (C3, k=0) | 1.028 | 0.968 [0.83, 1.12] | -0.060 | 0.54 | +0.04 | -0.107 |
| R_W15 | 1.028 | 0.950 [0.80, 1.08] | -0.079 | 0.48 | -0.16 | -0.157 |
| R_W30 | 1.028 | 0.939 [0.81, 1.09] | -0.090 | 0.47 | -0.16 | -0.181 |
| R_A + R_W15 | 1.028 | 0.981 [0.85, 1.10] | -0.047 | 0.56 | +0.44 | -0.075 |

# Conclusions

1. **Step C explains part of the flattening, not all of it.** Removing C1's campaign-length bias (R_A) takes the
   excess trend from -0.19 to -0.11 dex per decade of Meijer flux and the slope shift from -0.09 to -0.06. The worst-case
   width under-count (R_W15) adds only ~0.03. About half of the trend (~0.1 dex/decade) is left unexplained by C, B (S)
   and E. (In Meijer space R_A matters more than its Q-space slope suggested: the D1 units, Kuizenga Rhine, Jia/van
   Calcar Saigon, Pahang, Kuantan, Chao Phraya, sit at high Meijer flux.)
2. **Width extrapolation is not the main suspect.** Kuizenga, van Emmerik 2023 and Jia already scale each segment by
   river width / observation width. Only van Calcar 2019 sums sections without a stated track width, and even the
   worst case (15 m track) moves the slope by 0.014. Independent check seen before freezing: van Calcar's Saigon count
   lies inside the 2018 width-scaled range at the same bridge, so there is no sign of a large under-count there.
3. **No promotion of the 85 units** (frozen section 5): R_A + R_W15 meets (b) and (c) but R_W is not adoptable without
   source evidence; R_A alone misses (b) (shift -0.060) and (c) (-0.107); and R_A was not proposed by the model-free
   step (its Q-space slope -0.035 > -0.05). With R_A + R_W15 the item units would also sit +0.44 dex above the fit.
   **The 66-unit fit stays primary, the 85-unit fit stays a sensitivity.**
4. Separate from the slope: C1 leaves item units ~0.25 dex low on average (D1 bias). This supports switching the item
   annualisation to C3 for the level of the item fluxes (C's own blind validation already ranked C3 best). That is a
   decision for Pablo, not made here.

# Open
- Ask van Emmerik / van Calcar (TOC-adjacent) for the section-to-flux code of the 2019 paper (supplementary .m only
  plots) to settle H_W.
- Remaining ~0.1 dex/decade: selection (small urban hotspot rivers among item units) or the model itself; not testable
  with 19 units.

# Addendum 2026-12-12: C3 adopted for item rows (declared deviation)

Pablo adopted C3 (naive x 365.25 shifted by the C0 design bias, k = 0) as the primary annualisation for item-count
rows. Justification is the blind ground-truth validation of Workstream C (best held-out score, 0.375 vs 0.392 for C1;
k ~ 0.05 in every fold), not the slope. Mass snapshot rows keep C1. This is a deviation from C's parsimony rule and
from the frozen W section 3 (which did not propose R_A); the W promotion thresholds are NOT relaxed.

Implementation: `V3_C_ITEMS=C3` in `scripts/v3_C_combined_U3_param.py` -> `combined_U3_*_v2_C3.csv`;
`V3_C_ITEMS=C3 scripts/v3_U3_tobit.py` -> `results/v3_U3_tobit_C3.md`.

| set | C1 with items | C3 with items |
|---|---|---|
| all (85) | 0.936 [0.80, 1.09] | **0.968 [0.84, 1.12]** |
| Pacific (24) | 0.562 [-0.05, 1.48] | 0.563 [0.02, 1.43] |
| Atlantic (56) | 0.848 [0.62, 1.10] | 0.855 [0.63, 1.11] |

Item class offset vs weighed units (OLS, all units): C1 -0.26 +/- 0.28 dex -> **C3 -0.01**: with C3 the
item-derived fluxes sit at the same level as weighed fluxes relative to Meijer. Shift with items -0.060 (threshold
0.05) and excess trend -0.107 (threshold 0.10): by the frozen rule the 85-unit fit stays a sensitivity, now a close one.
