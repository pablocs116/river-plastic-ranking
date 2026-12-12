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

## Update round R1 → rule v2 (2026-12-11, prereg addendum A2; procedure fixed before collecting)

Two new blind agents (pending sources + high-income sweep). Added under the unchanged A1 criteria:
Husrin 2022 Citarum estuary (2.5 cm net; 9.6 / 8.6 g), Osaka Prefecture Neya River skimmer boats FY2021/22/25
(25–64 g, ~44 g typical, HIC), Fukuoka Prefecture floating dust-fence nets FY2023/24 on 5 rivers (1.6–14.6 g,
wet, HIC; tables partly scrambled in extraction → provisional). Excluded by A1: Osaka sea harbours, intake
screens, Tokyo drainage pumping station, Catchy pilot (plastic count inferred), duplicates of Rotterdam/Saigon.
Primary set: **21 studies (8 HIC)**, 50 rows.

| Family | Fit | LOSO MdAE | ×2 | ×3 | 90 % cov. |
|---|---|---|---|---|---|
| **B1 v2** | μ = 1.234 (se 0.123), τ = 0.553 | **0.49** | 32 % | 52 % | 86 % |
| B2 v2 | 1.03 + 1.02·log(cut/2.5) + 0.21·[non-HIC] | 0.54 | 25 % | 46 % | 99 % |
| B3 | unchanged (no new category studies in the primary set) | 1.37 | | | |

**Rule v2 = B1: m_item = 17.1 g, σ = 0.567 dex, 5–95 % 2.0–146 g** (v1: 17.0 g, σ 0.623). Applied:
`B_applied_v2.csv`. The point value is unchanged; the interval narrows.
Sensitivities v2: dry only 18.3 g (17 studies); with all-litter rows 14.3 g (28 studies).
**The income effect shrinks from 0.62 to 0.21 dex** (± 0.25): Japanese rivers are as heavy as Asian ones (Osaka) or
light (Fukuoka). European surface studies (Rotterdam 5.5, Deba 5.3, Cologne 24) remain on the light side, but a
"Europe" covariate was not pre-registered and is not added. B2-HIC sensitivity now gives 10.8 g (Stibora swap ×6.4).

## Round R2 (2026-12-11 21:00 UTC, same A2 procedure): sources obtained via the browser

- Blondel & Buschman 2022 Data Sheet 1: per-survey g/m3 and items/m3 by layer (28 surveys). Pooled g/item: surface 0.048,
  middle 0.025, deep 0.075. Nets are 3×4 mm mesh and the catch includes <5 mm nurdles, so QC (b) excludes it from B.
  Kept for E.
- van Emmerik et al. 2019 Sci. Rep. Dataset 1: 3,022 individually weighed Saigon items (mean 10.06 g, median 4.3 g,
  which confirms the v1 row) with polymer classes, mapped to B categories (PET→bottles, PS→food containers,
  EPS→foam, PO hard→rigid, PO soft→film, rest→other). This adds a 6th B3 study: B3 LOSO MdAE 1.15 dex vs B1 0.55 on
  the same studies. B3 still fails. B1 v2 is unchanged (17.1 g).
- Not obtained: Gasperi 2014 (open copy at enpc.hal.science/hal-01067211, needs manual save); Elsevier items (captcha).

## Round R3 (2026-12-12, files downloaded by Pablo; same A1/A2 criteria)

- Gasperi 2014 (Seine booms): mass percentages of crushed debris only, no item counts → not a pair.
- Velimirovic 2022 (Sea Scheldt anchor nets, 0–10 m): ≈0.24 g/item, but it is a water-column sample → layer=depth (for E).
- de Lange 2023 4TU dataset: riverbank items → bank sensitivity only (already in as 6.1 g/item).
- Cowger 2022 OSF archive: per-sample weighed mass exists, but the image-analysis particle tables include sub-5 mm particles
  (e.g. 1,384 particles in 0.07 g, none with Feret ≥ 5 in most tables), so the ≥0.5 cm items cannot be isolated → QC (b/c).
- None of these enters the primary set, so **rule v2 (17.1 g) is unchanged and no re-run is needed**.
