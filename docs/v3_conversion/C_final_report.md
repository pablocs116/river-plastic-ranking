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
