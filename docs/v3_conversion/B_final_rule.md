---
title: "Workstream B: frozen item-mass rule (B1 + sub-rule P)"
date: 2026-12-11
status: FROZEN 2026-12-11, before any model comparison. Selected by the pre-registered LOSO rule (B_preregistration.md §4).
blind: no Meijer 2021 / Lebreton 2017 value or model column was seen while collecting, fitting or selecting.
---

# Frozen rule

**m_item = 17.0 g per visible plastic item** (B1, global random-effects mean of 15 independent studies),
log10 m = 1.231, predictive σ = 0.623 dex, **5–95 %: 1.6–181 g**.

**Sub-rule P** (all-litter counts only): reported plastic item share if the source gives one (Kuizenga 2023 0.84;
Pogojeva 2023 0.45 / 0.74 / 0.73), else pooled **P = 0.86 (5–95 % 0.41–0.98)** from 11 studies (LOSO MdAE 0.05 dex).

**Combined (with C and E):** plastic t/yr = items_yr (C) × P × m_item (B) × R_mass 1.33 (E, E0_mass_v2);
σ_total = √(σ_C² + σ_B² + σ_P² + σ_E²), with σ_B = 0.623 dex. Applied values: `B_applied.csv` (44 item rows).

# Evidence

Reference set `item_mass_reference.csv`: 132 rows from 4 blind agents (~45 studies) → **primary set 30 rows /
15 studies** (surface water, plastic, weighed, ≥0.5 cm, not derived; QC in prereg addendum A1).

| Study | River (country) | Gear | g/item |
|---|---|---|---|
| maclean2023 | Liesbeek + canals, Cape Town (ZAF) | booms/traps ≥1 cm | 3.5 |
| minh2020 | Hau (VNM) | trap | 4.2 |
| ruiz2022 | Deba (ESP) | barrier ≥6 cm | 5.3 |
| rotterdam_pool | Nieuwe Maas (NLD) | harbour traps | 5.5 |
| rahma2022 | Keruh, Kalisantri (IDN) | barrier 2.5 cm | 5.7 |
| vanemmerik2018 | Saigon (VNM) | trawl 4 cm | 5.9 |
| vanemmerik2019 | Saigon (VNM) | trawls, n=3022 | 10.1 |
| limpiteeprakan2020 | Mekong (THA) | surface net | 10.6 |
| thanh2025 | Hau (VNM) | net trap 1 cm | 12.0 |
| gnann2026 | Rhine, Cologne (DEU) | KRAKE trap (wet) | 24.3 |
| aseano2022 | Imus (PHL) | trawl 2.5 cm | 30.9 |
| manomaivibool2020 | Mekong (THA) | trap (wet) | 32.7 |
| cordova2019 / 2021 / 2022 | Jakarta outlets, Citarum (IDN) | 75 m × 1.5 m nets, 5 cm mesh | 141 / 209 / 171 |

# Validation (leave-one-study-out, 15 folds)

| Family | Fit | LOSO MdAE | ×2 | ×3 | bias | 90 % cov. |
|---|---|---|---|---|---|---|
| **B1** | μ = 1.231 (se 0.158), τ = 0.603 | **0.49 dex** | 28 % | 46 % | +0.00 | 84 % |
| B2 | 0.62 + 1.56·log(cut/2.5) + 0.62·[non-HIC], τ = 0.507 | 0.52 | 30 % | 45 % | +0.09 | 87 % |
| B3 (5 category studies) | category means | 1.37 | 20 % | 27 % | +0.91 | – |

B2 does not beat B1 by ≥ 0.05 dex → **B1 selected**. B3 fails (category masses are not transferable between the
Indonesian 5 cm nets and the European traps). MdAE 0.49 dex sits just under the pre-registered "weak" threshold
(0.5 dex): item mass is the largest single uncertainty in the conversion (factor ≈ 3 typical error).

Sensitivities: drop wet-mass studies → 15.7 g (MdAE 0.49); add all-litter rows → 12.7 g (21 studies, MdAE 0.40);
drop the three Cordova studies (red team) → 9.4 g (sd 0.34 dex); median of study means 10.4 g.

# Read before using it (red-team flags)

1. **B1 vs B2 diverge in high-income rivers.** B2 predicts 4.2 g for HIC at 2.5 cm vs 17.5 g non-HIC (β = 0.62 ±
   0.35 dex, 3 HIC studies). B2 lost by LOSO, so B1 stands, but European visual units would shift +1.0 dex with B1
   and only +0.4 dex with B2. The re-test must report both (prereg §7).
2. **Cordova drives the mean up.** Without it the rule would be ~9 g. It passes every pre-stated QC criterion.
3. **Secondary analysis (Stibora 2026 rows).** Their harmonisation uses an effective item mass of √(0.53·5.4) ≈ 1.7 g
   (1.8 g Seine), traced to Dutch riverbank (de Lange 2023), Rotterdam traps (Vriend 2020) and estuary stow nets.
   Swapping only item mass: ×10.1 (+1.0 dex) with B1, ×2.5 (+0.39 dex) with B2-HIC. `B_secondary_stibora_swap.csv`.
   Their visibility step (÷0.63–0.70) must not be stacked with E's ×1.33.

# Changes after freezing

None.
