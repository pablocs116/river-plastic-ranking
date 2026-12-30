---
title: "Addendum R6: Tiber main mouth, Aarhus, Odaw full year, and delta basins"
date: 2026-12-30
status: decisions committed (d9ece0a) before running the matching, the conversion or the fit; results added below the same day
blind: PARTLY. The author knew the U3 results (96 units, slope 0.978, shift -0.0502 against a limit of 0.05) and had seen that the Tiber, Odaw and Rhine outfalls are already in the database. The Meijer values of the Aarhus outfall and of the Mekong, Red River and Po delta outfalls had NOT been looked at. Every choice follows an existing rule or precedent where one exists.
---

# Commitments

- The 66-unit fit stays the primary result **whatever this batch gives**. The 0.05 limit is not moved.
- Everything below enters together. No river is added or dropped after seeing the fit.
- All sensitivities listed are reported.

# Part 1. New item-count rows (existing rules)

1. **Tiber, both mouths** (`tiber2025_total`). STOTEN 2025, S0048969725003031: visual counts at the Fiumara Grande (80 m) and the
   Fiumicino canal (30 m), March 2021 - February 2022, 48 surveys, litter > 2.5 cm. Value as printed: 104 items/h, all litter,
   90.3 % plastic. The source aggregates the two sites "to have an estimate of the total input" and prints 9 x 10^5 items/yr
   from the Tiber to the sea (= 104 x 8,760), so 104 is read as the river total. The wording does not exclude a mean of the two
   sites: sensitivity x 2. The old Tiber exclusions concerned the minor canal alone and stay. Full year, no annualisation.
2. **Aarhus** (`aarhus2025_2021`, `aarhus2025_2024`). MPB 2025, S0025326X2501389X: boom at 100 m from the mouth, 9.5 of 10 m of
   width, top 30 cm. 63,035 pieces in 364 days (60.85 % plastic) and 18,725 in 365 days (59.05 %). Two rows, one unit (median).
   A capture device is a **lower bound** (precedent: trash wheels); sensitivity: not censored. Width x 1/0.95 (C rule).
   Visibility: **no x 1.33**, because rule E0_mass_v2 is "never to nets, traps or devices". The two U3 scripts multiplied every
   item row by 1.33; until now all item rows were visual, so restricting it to visual and camera rows changes no old value.
3. **Odaw, full year** (`pinto2024b_odaw_bridge7`). 4TU 10.4121/e73386f8-a10b-40a0-a91e-6be425ef8806: bridge 7 (Ring road, 5.1 km from
   the mouth), 35 days in 13 months, Dec 2021 - Dec 2022. Value: plastic items per 2-min count x 30, summed over sections, mean
   over days (the authors' method; it reproduces the printed 890 items/h for Dec 2021), negative flow kept with its sign.
   It **replaces** `pinto2024_odaw_bridge7` (3 of the same 35 days), which becomes a variant. Same bridge as before, so the site
   choice is not reopened. Sensitivity: bridge 8 (3.5 km from the mouth), days with negative flow left out.
4. Item mass 17.1 g (B1 v2), sub-rule P1, C3 annualisation, item rows never in the primary test.

# Part 2. Delta basins (new rule)

5. **Rule.** For a measurement made above or inside a multi-mouth delta, the model value is the **sum of the Meijer outfalls
   of the whole delta**, and the observation is a **lower bound**: it misses the plastic that enters in the delta downstream
   of the site. Tobit, right-censored. Sensitivity: the same units not censored.
6. **Which outfalls.** All outfalls of `river_outfalls.csv` (coordinates only) in a fixed box, chosen from geography:
   Mekong 9.40-10.40 N, 106.00-106.95 E (38 outfalls); Red River - Thai Binh 19.85-20.95 N, 105.98-107.05 E (24);
   Po 44.75-45.13 N, 12.25-12.60 E (3). Small coastal streams inside the box are included.
7. **Mekong** (`mekong2023`, below Phnom Penh): export towards the delta = Mekong downstream + Bassac, per season; ranges by geometric
   mean, visual (dry-season) rows x 1.33; annual value = mean of the wet and dry campaigns. The Tonle Sap and the upstream site are
   not added (they are counted in the downstream site). `haberstroh2021` stays a variant. Can Tho (`mrc2022`) samples one
   distributary inside the delta and stays excluded.
8. **Red River** (`vanthi2024_nhattan`, above the bifurcation): existing value x 1.33.
9. **Po** (`ispra2024_po`): existing harmonised item value (one branch, so also a lower bound).
10. Sigma: the unit's existing sigma; for the Mekong the V2 fallback 0.64 dex.
11. The delta units are **not** given `match_status = ok`: they never enter the primary test and are added only in
    `scripts/v3_R6_deltas.py`.

# Part 3. Correction: width of the Red River rows

12. The three `vanthi2024` rows say `width_covered_frac = 1.0`, but their value is the sum of the counting points (18, 6 and 5
    points on 852, 642 and 218 m), each a strip of unstated width. The field is emptied and the rows are marked as lower
    bounds. The value is not changed. Sensitivity for the delta unit: strips of 15 m (precedent Hagenbeek 2026, Workstream W),
    which multiplies Nhat Tan by 852 / (18 x 15) = 3.16.

# Fits reported

(a) 66 units; (b) 96 units as before; (c) with Part 1; (d) with Parts 1 and 2; each sensitivity on (d); Pacific basin split.

---

# Results (added after the fit; nothing above was changed)

Full table with every sensitivity: `results/v3_R6_deltas.md`.

| fit | n (censored) | slope [95 % CI] | shift vs 66 |
|---|---|---|---|
| (a) 66 units, primary | 66 (12) | 1.028 [0.894, 1.190] | |
| (b) 96 units, before R6 | 96 (15) | 0.978 [0.857, 1.094] | -0.050 |
| (c) + Part 1 | 98 (16) | 0.958 [0.862, 1.079] | -0.071 |
| (d) + deltas | 101 (19) | 0.965 [0.860, 1.086] | -0.063 |

- The primary result does not change. The item set moves **further from** the 0.05 limit, so it stays a sensitivity.
- Over the six sensitivities of (d) the slope is 0.946 to 0.973 and the shift -0.055 to -0.083: none meets the limit.
- Excess trend of the item units (limit 0.10): +0.044 -> +0.020 dex per decade with Part 1, so the trend limit is met.
- Pacific: 0.588 [0.019, 1.532] -> 0.604 [0.165, 1.442] with the Mekong and the Red River. Still undetermined.
- Tiber 18.8 t/yr against 34.4 in the model (ratio 0.55). Aarhus: ratio 0.95 (lower bound). Odaw: 98 t/yr with the full year against
  407 with December 2021 alone, ratio 0.08 (it was 0.31).
- Deltas, observed lower bound / sum of the outfalls: Mekong 1,385 / 1,898 t/yr (0.73); Red River 89 / 4,701 (0.019; 0.060 with
  15 m strips); Po 6.3 / 6.7 (0.94).

## Seen only after the fit (post hoc, not used)

- One at a time on the 96 units: Tiber 0.978, Odaw 0.972, Aarhus 0.964. Most of the drop is the Aarhus unit, a small river, although it is
  censored.
- Two outfalls in the delta boxes already have a weighed unit in the primary set: `cleancurrents|17321;17170` (Red River)
  and `vanderwal2015_po|24243`. The delta units are therefore not fully independent. Without those two older units (d) gives 0.980;
  without the Po delta unit 0.971. The two Po measurements also disagree: 65.6 t/yr by nets in 2015 against 6.3 (one branch, visual counts).
- The Tiber now has two units on one outfall that disagree by a factor of 28: 0.67 t/yr (`stibora2026_tiber`, primary set) and 18.8 t/yr (this
  source, item set). The primary set keeps the first, as committed.
- The Mekong value rests on one wet campaign with nets: the wet season is 96 % of the annual mean.

## How it was run

In the cloud, without the gitignored inputs. The trash-wheel rows, HydroRIVERS matches and ERA5 factors of existing rows were reused
from the committed tables, and all older rows came out unchanged except the intended edits (Part 3, the Odaw variant). The Meijer value
of outfall 25210 (Aarhus) was read from `recalibrated_emissions_v1.csv`, whose row alignment was checked on 174 matched rows; its
HydroRIVERS attributes were blank.

The full pipeline was then run on the laptop with all the raw data (97549cc). Every fit and unit value is identical. The default matching
rule gives the same Aarhus outfall (25210) and fills its attributes (basin 336 km2); only `snap_km` and notes changed for the Tiber and Odaw rows.
