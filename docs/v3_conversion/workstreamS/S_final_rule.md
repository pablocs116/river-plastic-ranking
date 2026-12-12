---
title: "Workstream S: river-size-dependent item mass, result"
date: 2026-12-12
status: FINAL. Selection by the frozen rule in S_preregistration.md §3. No Meijer/Lebreton value used.
---

# Result: B1 stays (17.1 g, constant). Item mass does not grow with river size.

Reference set: B v2 primary, 50 rows / 21 studies, Q = long-term mean discharge at the site (`q_reference.csv`,
0.05 to 9000 m3/s, 3.9 decades). x = log10(Q/100). Script `scripts/v3_S_size_item_mass.py`, output `S_fit.json`.

| Family | Fit (log10 g) | tau | LOSO MdAE | x2 | x3 | bias | 90 % cov |
|---|---|---|---|---|---|---|---|
| **S0 = B1 v2** | mu 1.234 (se 0.123) | 0.553 | **0.487** | 33 % | 43 % | +0.005 | 86 % |
| S1 | mu 1.231 + **gamma -0.017 (se 0.096)** x | 0.567 | 0.486 | 29 % | 43 % | +0.021 | 85 % |
| S2 | + cut-off 0.90 (se 0.62); gamma -0.002 (0.094) | 0.550 | 0.555 | 14 % | 43 % | +0.019 | 89 % |

Selection: S1 improves MdAE by 0.001 dex (needs >= 0.05) and gamma's 90 % CI [-0.18, +0.14] includes 0 → **not selected**.
S2 is worse. Within-study slope (7 studies that sample rivers of different size, study fixed effects): **-0.11 ± 0.16**.

Sensitivities (not used for selection):

| Subset | studies | gamma | 90 % CI |
|---|---|---|---|
| all primary | 21 | -0.02 | [-0.18, +0.14] |
| Q quality med/high only | 14 | -0.15 | [-0.36, +0.06] |
| without Cordova | 18 | +0.03 | [-0.08, +0.15] |
| dry mass only | 17 | -0.11 | [-0.31, +0.08] |
| without Japan | 16 | -0.05 | [-0.24, +0.14] |

**What this rules out.** The U3 review found the 19 item units fall ~0.19 dex per decade of size relative to the model.
An item-mass effect of that size (+0.19 dex/decade) lies above the 90 % upper bound in every subset (max +0.15).
Light items in big rivers (Mekong 4-33 g, Rotterdam 5.5 g) and heavy items in small ones (Jakarta 5 cm nets ~150 g, Osaka
skimmers ~44 g) are the pattern, not the reverse. Gear cut-off explains more than size (S2 coefficient +0.9, imprecise).

**Depth correction (prereg §5).** Only 3 mass-by-layer rivers: Mekong R_mass 1.004 (Q ~ 15 000), Waal 1.57 (1 500),
IJssel 1.50 (400). If anything R_mass falls with size, so a size-dependent E would make the trend worse. Not fitted.

**Model-free check (prereg §3b).** With S = B1 the paired items-minus-weighed differences are unchanged:
Ciliwung (Q ~15) +1.35, Saigon (200) -0.75, Citarum (200) -2.22, Oude Maas/Rhine (~1 000) -0.19 dex. Four outfalls, spread
1.5 dex: consistent with a negative size trend but far too few to estimate one.

# Consequence for U3
The selected rule equals B1, so the U3 Tobit (85 units) is unchanged by construction: slope 0.94 stays as reported in
results/v3_U3_tobit_review.md. The non-selected S1 would move item units by at most 0.05 dex (|gamma| x 3 decades),
not enough to matter. **The 85-unit set cannot be promoted to primary on the basis of an item-mass fix; the 66-unit
result stays primary and the 85-unit one stays a sensitivity, with the size trend reported as unexplained by item mass
or by the depth correction.**

# Where the trend may come from (not tested here)
1. Workstream C width/annualisation on visual counts: on wide rivers observers count a strip and the cross-section
   extrapolation, and the 1-3 day campaigns (~-0.3 dex low per C), may scale with width.
2. Selection of which item studies exist: small urban item units (Ciliwung, Odaw, Pulauan) are hotspots.
3. The model itself (the weighed units do not show it, per the review, but they cover a different set of rivers).
