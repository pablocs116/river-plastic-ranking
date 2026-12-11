# Workstream C final report: point-in-time counts and snapshots -> annual flux

2026-12-11. Pre-registration: `docs/v3_conversion/C_preregistration.md` (frozen SHA-256 3a852c00...05a3ac65; after the
changelog A1-A4, added after validation and before unblinding: 792e771c...ec6f6). Nothing committed.
Outputs of the frozen rule hashed before unblinding: annualised_C.csv 347372e4..., annualisation_rule.csv 56980e04....

## 1. Validation on ground truth (blind)

Simulated campaigns on long records: Three Rivers cameras (Ozama 3 yr daily, Umgeni 2.5 km 2 yr daily), KRAKE Rhine
(14-day samples), 3 Baltimore Trash Wheels, 8 Clean Currents rivers (monthly). 12 river groups, leave-one-group-out.
Umgeni 0.25 km and Chao Phraya had no year with >= 9 valid months and dropped out by the frozen rule.

Held-out primary score (mean MdAE over D1, D3, D7, M2, dex): C0 naive 0.398, **C1 ERA5 k=1 0.392**, C2 ERA5 k free
0.389, C3 C1 + design bias 0.375. By the frozen parsimony rule (simplest within 0.02 dex of best) **C1 is chosen**;
C0 missed by 0.003 dex.

| design | groups | C1 median bias (dex) | C1 MdAE | 5-95 % of error | sigma_A |
|---|---|---|---|---|---|
| D1 (1 day) | 2 | -0.33 | 0.48 | -1.57 to +0.63 | 0.67 |
| D3 | 2 | -0.31 | 0.49 | -1.34 to +0.66 | 0.61 |
| D7 | 3 | -0.17 | 0.32 | -1.10 to +0.59 | 0.51 |
| D14 | 4 | -0.15 | 0.31 | -1.04 to +0.58 | 0.49 |
| D30 (1 month) | 11 | +0.08 | 0.45 | -1.18 to +1.07 | 0.68 |
| M2 (2 months) | 12 | +0.01 | 0.28 | -0.72 to +0.72 | 0.44 |
| M3 (>= 3 months) | 12 | -0.03 | 0.18 | -0.56 to +0.51 | 0.33 |

Findings:
1. **Short campaigns land low.** Flux is right-skewed (events), so a 1-3 day campaign underestimates the annual mean by
   a median factor ~2 (-0.3 dex); it fades by 7-14 days and vanishes with visits in >= 2 months.
2. **The ERA5 runoff seasonal factor does not help.** The fitted exponent is k = 0.05 in every held-out fold (i.e.
   no correction), and for single-month campaigns C1 is clearly worse than doing nothing (MdAE 0.45 vs 0.18 dex).
   Plastic flux seasonality in these records does not follow ERA5 basin runoff climatology.
3. **Negative-result criterion met for single days:** the D1 5-95 % range spans 2.2 dex (> +/- 1 dex). A one-day
   count fixes the annual flux only to an order of magnitude. Multi-month campaigns (M2/M3) are within ~x2-3.
4. Caveat: D1/D3 rest on only 2 rivers (Ozama, Umgeni) with daily camera data.

## 2. Application (frozen rule C1)

`annualised_C.csv`: 44 item rows -> `items_yr` with 5-95 % range (D1 24, D3 1, D7 1, M2 7, M3 6, full year 5); 27
mass snapshot/partial rows -> sigma_A added in quadrature (median sigma_obs 0.24 -> 0.50 dex). Width: Pogojeva (3,
unknown observed width) -> lower bound. Day/night sigma_D 0.15 dex on visual rows. 12 tidal rows flagged. The two
vanemmerik2023 flood-day rows are not annualised (A4). Final mass = items_yr x m_item (B) x R_vis (E).
Note the extreme ERA5 factors C1 produces (e.g. vancalcar2019 Saigon, March: S = 0.06 -> x16).

## 3. Unblinded tests

**U1, mass snapshot/partial rows in the model test (11 units)**, median log10(obs/Meijer): C0 -0.35, C1 -0.14,
C2 -0.34, C3 -0.11. SD between units ~1 dex in all cases. The campaign-length bias explains at most ~0.1-0.2 dex.

**U2, item units (19), scale-free**: Spearman with Meijer 0.71 for raw items/day and C0/C2; 0.67 with C1, 0.68 with
C3; SD of log ratio 0.89 -> 1.00 with C1. Same pattern without lower bounds (0.65 -> 0.60) and without tidal sites.
The ERA5 correction adds scatter, consistent with the blind validation. (The mean of log items/Meijer is not
reported, so nothing here leaks into Workstream B's item mass.)

## 4. Conclusions

- Annualisation is not what makes converted values sit low: correcting campaign length moves snapshots up ~0.1-0.2
  dex, well short of the 0.63 dex method offset.
- The honest uncertainty of a snapshot is large (sigma_A 0.3-0.7 dex) and should travel with it; this halves the
  weight of snapshot rows in weighted fits.
- The ERA5 k = 1 seasonal factor in the current pipeline is not supported by ground truth (k ~ 0). It was kept as the
  frozen choice by a 0.003 dex margin; switching to C0 (no seasonal factor) would be a declared deviation that the
  blind evidence supports on its own (k = 0.05 in all folds, D30 result). Decision for Pablo.

## 5. Open

- U3 combined mass re-test with Workstream B (m_item) and E (R_vis).
- Day/night factor is an assumption (no published ratio); tidal net fraction only as sensitivity (x 0.27).
- More daily ground-truth series would firm up D1/D3 (only 2 rivers).

## 6. U3: combined mass re-test (C + B + E), 2026-12-11

Script `scripts/v3_C_combined_U3.py`; outputs `combined_U3_summary.csv`, `combined_U3_units.csv`,
`combined_U3_paired.csv`. Item rows: t/yr = items_yr (C1) x P_plastic x m_item (B1 17.0 g) x 1e-6 x 1.33 (E0_mass_v2);
sigma = sqrt(sigma_obs_C^2 + sigma_B^2 + sigma_P^2) (median ~0.8 dex). Existing rows with E0_mass_v2 except Stibora.
Unit level = median log10 per analysis unit. **19 new item units** (3 Pogojeva lower bounds), added to 24 weighed, 33
Stibora and the other converted units.

Median log10(obs/Meijer) per class (primary): weighed -0.46, **item-derived -0.68** (-0.65 without lower bounds),
Stibora converted -1.13. OLS lr = a + class dummies (all units): c_items = **-0.26 +/- 0.28** (not significant;
weighted -0.29), c_stibora -0.53. Without lower bounds c_items = -0.71 +/- 0.32 (the weighed baseline moves, because
most weighed collection rows are lower bounds). Spearman over all units 0.773 without items -> 0.776 with them;
items alone 0.60 (16 units). Slope of log obs on log Meijer 0.86.

| scenario | median lr items | c_items (all) | Spearman all units | items-only Spearman |
|---|---|---|---|---|
| primary C1, B1+P, E | -0.68 | -0.26 +/- 0.28 | 0.776 | 0.60 |
| B2 (HIC 4.2 g) | -0.94 | -0.38 | 0.787 | 0.70 |
| B1 without Cordova (9.4 g) | -0.94 | -0.52 | 0.772 | 0.60 |
| C0 (no ERA5 factor) | -0.87 | -0.20 | 0.785 | 0.66 |
| E off | -0.80 | -0.38 | 0.773 | 0.60 |
| Stibora swap x factor_B1 | Stibora -1.13 -> -0.26 | c_stibora -0.53 -> +0.45 | 0.668 | |
| Stibora swap x factor_B2_HIC | Stibora -1.13 -> -0.87 | c_stibora -0.53 -> -0.16 | 0.742 | |

Paired same-outfall comparison, item-derived vs weighed (no model involved, 4 outfalls): Saigon -0.75, Rhine -0.19,
Ciliwung +1.35, Citarum -2.22; median -0.47 dex (C0 -0.42). Too few and too scattered to conclude.

Reading:
- With C + B + E, the new item units sit ~0.2 dex below weighed data relative to Meijer (not significant), far
  from the -0.6 to -0.7 dex of the existing converted (Stibora) class. They do not degrade the rank agreement.
- The Stibora converted offset is essentially an item-mass question: replacing Stibora's effective item mass
  (~1.7-1.8 g) with B1 removes it and overshoots (+0.45 dex vs weighed); with the HIC B2 value (4.2 g) the gap
  shrinks from -0.53 to -0.16 dex. Which one applies is the B2 vs B1 question for European rivers.
- Every item-derived value carries ~0.8 dex of uncertainty (item mass 0.62 dex dominates, then the annualisation).
