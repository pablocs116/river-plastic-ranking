# V3 manual checklist — things Claude cannot do

Claude extracts everything it can reach automatically (Europe PMC, Frontiers, open data files).
This list is only what is **blocked** (login, bot protection, paywall) or needs **a human judgement**.

**How to use it**
1. Work top to bottom; the items are ordered by value. Each says how long it should take.
2. When a step says *save file*, put it exactly in the folder given (create it if missing). `data/raw/` is
   not committed to git, so files there are safe to download.
3. Record what you found in **`data/reference/v3/manual_findings.csv`** (one row per item is already
   there: fill `status`, `result`, `file_saved_to`, `notes`). Plain text is fine; Claude will read it.
4. Tick the box here, then tell Claude "manual items done" and it will extract the data from your files.

`status` values: `done`, `not_found`, `blocked`, `skipped`.

---

## A. Quick checks (≈ 15 min in total)

- [x] **M1 — Trash Wheel weight unit** (5 min) — done: US short tons; no plastic share by weight published
  1. Open https://www.mrtrashwheel.com (FAQ / "Trash Wheel Stats") and the Healthy Harbor reports
     (https://www.healthyharborbaltimore.org).
  2. Find whether "tons" means **US short tons (907 kg)** or **metric tonnes (1,000 kg)**.
  3. While there: is a **plastic share by weight** of the catch published anywhere? (Only item counts are in
     our dataset.)
  4. Record: unit, plastic share (if any), link.

- [x] **M2 — Spot-check Claude's reading of the European table** (5 min) — done: 5/5 identical
  1. Open `data/raw/v3/stibora2026/supp/es6c03752_si_001.pdf`, pages S10–S11 (Table S4).
  2. Open `data/reference/v3/extractions.csv` and filter `source_key = stibora2026`.
  3. Compare 5 rows of your choice (river, lat, lon, Min, Max). Note: Drini's lat/lon are swapped in the
     PDF; Claude corrected that on purpose.
  4. Record: "5/5 match" or which rows differ.

- [x] **M3 — Confirm the Rhine reading** (5 min) — done: agree; ~30 t/yr plastic is the visual-comparable value
  1. Open https://pmc.ncbi.nlm.nih.gov/articles/PMC12863643/ (Gnann et al. 2026).
  2. In *Results* find "surface flux ... 202.6 tonnes" and "linear ML discharge ... 2,169.0 t";
     in *Methods* find how the linear model is defined.
  3. Check Claude's claim: the headline 446–697 t/yr of plastic applies the trap's 0–0.8 m concentration
     to the **whole** river discharge, while the surface-flux variant (≈ 30 t/yr plastic) is the one
     comparable to visual counts.
  4. Record: agree / disagree + one sentence.

## B. Downloads that are blocked for Claude (≈ 30–45 min)

- [x] **M4 — Clean Currents Coalition dataset** (10 min) — done: Zenodo 10.5281/zenodo.20736370 v3, CC-BY-4.0
  1. Go to https://zenodo.org and search `Clean Currents Coalition` (or open the paper
     https://doi.org/10.1016/j.jenvman.2025.126354 → "Data availability" → Zenodo link).
  2. Take the **latest version** (should run to 2025; ~v3). Note its DOI and licence.
  3. Download **all** files (CSV + README) into `data/raw/v3/manual/cleancurrents/`.
  4. Record: Zenodo DOI, version, licence, file names.

- [x] **M5 — Clean Currents paper PDF** (5 min, needs library access; skip if none) — done: wet-weight collection totals, not fluxes
  1. https://doi.org/10.1016/j.jenvman.2025.126354 → download PDF (and supplementary material).
  2. Save to `data/raw/v3/manual/brewster2025/`.

- [x] **M6 — Citarum, Java (~1 t/day)** (10 min) — done: Cordova et al. 2022 MPB 175:113338
  1. Search Google Scholar for `Citarum floating litter flux tonnes per day` / `Citarum macroplastic
     river outlet` (an AGRIS record mentions 1.01 ± 0.19 t/day reaching the sea).
  2. If you find the paper, save the PDF to `data/raw/v3/manual/citarum/`.
  3. Record: title, authors, year, DOI.

- [x] **M7 — RiSIM, Japan camera monitoring** (5 min, needs library access; optional) — done: SI only, 3 days on a small river, not used
  1. https://doi.org/10.1016/j.watres.2025.124678 (Kataoka et al. 2025, Water Research) → PDF +
     supplementary data.
  2. Save to `data/raw/v3/manual/risim/`.

- [x] **M10 — Coordinates of the Jakarta river outlets** (10 min) — done: in multi_sites.csv; Marunda ambiguous (2 candidate points)
  1. Open https://pmc.ncbi.nlm.nih.gov/articles/PMC6904567/ (Cordova & Nurhati 2019), Figure 1 (map of
     the 9 outlets).
  2. In Google Maps, find where each river meets Jakarta Bay: **Dadap, Angke, Pluit, Ciliwung, Kali Item,
     Koja, Cilincing, Marunda, Bekasi**. Right-click the river mouth → copy the coordinates.
  3. Record them in `manual_findings.csv` (row M10, `result` column), e.g.
     `Dadap -6.08,106.70; Angke ...`. Approximate is fine (± 500 m).

## C. Contacts (only after A–B; drafts can be prepared by Claude)

- [ ] **M8 — Ocean Cleanup interceptor logs**: on hold until the database is ready (V3_PLAN L5).
- [x] **M9 — Odaw (Ghana) authors**: not needed. Claude resolved it: Table 2 gives period means
  (incl. a rain event), the text gives typical values; Table 2 is internally consistent.

## D. Round 2: paywalled papers for the remaining candidates (≈ 15 min, added 2026-12-08)

Save each PDF (and any supplementary file) in Downloads and tell Claude the file names. If ScienceDirect
gives a whole-issue zip again, that is fine: Claude picks out the article.

- [x] **M11 — Cimandiri (Java), ~300 kg/day of plastic at the mouth** (5 min)
  https://doi.org/10.1007/s10661-023-11831-4 (Environ. Monit. Assess. 2023) → PDF + supplementary material.
- [x] **M12 — Belém (Brazil), Tamandaré + Tucunduba net export** (5 min)
  https://www.sciencedirect.com/science/article/abs/pii/S0269749124019961 (Environ. Pollut. 2024) → PDF + SI.
  If there is no access, skip: Claude uses the SSRN preprint.
- [x] **M13 — Danube, Romania (93–100 t/yr total plastics)** (2 min, open access; only if Claude reports the
  download failed) https://link.springer.com/article/10.1186/s12302-024-00969-8
  **Download failed** (Springer returns an HTML page to scripts) → user download needed.
- [x] **M14 — Bago River (Myanmar), Hurley et al. 2025** (2 min, open access; Springer blocks scripts)
  https://doi.org/10.1186/s43591-025-00130-z → PDF + supplementary material.

Round-2 results (2026-12-08): M11 → `cordova2023_cimandiri_mouth` (model test); M12 → 4 `rosa2024_*` rows
(excluded: 3-12 km2 basins below HydroRIVERS resolution). Open access added: Red River 4TU raw counts
(`vanthi2024_*`, excluded like the Mekong: above a multi-mouth delta), Haberstroh 2021 Mekong (variants,
unreconciled with van Emmerik 2023), Kuizenga 2023 Rhine (21 bridges, items/h only). Rejected: Liedermann 2018,
van Calcar 2019 (figures only), Kataoka & Nihei 2020 (method paper, per-width flux), Saigon hyacinth papers
2021/2025 (items, entrapment not flux), Strokal 2023 SI Table 7 (secondary compilation). Not yet read: Talavera 2024
(Tullahan, items/h), Klang crowd-based 2020 (2,000-3,000 items/h).
M13 → 3 `procop2024_*` rows (Isaccea = primary, model test); M14 → 3 `hurley2025_bago_*` rows (items/h only).

---

### What Claude does meanwhile (no action needed)
Done 2026-12-08: Mekong, Odaw, Rhine–Meuse year-long series (Earth's Future), matching of all sites to
HydroRIVERS / Meijer outfalls. Round 2 (open access, Claude): Red River 4TU year-long counts, Haberstroh 2021 Mekong depth profile, van Calcar &
van Emmerik 2019 site table, Kuizenga 2023 Rhine bridges, Danube (Liedermann 2018; Romania 2024), Saigon (Schreyers
2021), Tullahan (Talavera 2024), Klang (van Emmerik 2020), Bago 2025, ISPRA 2024 Italian rivers, Black Sea (Aytan),
Kataoka & Nihei 2020 Edo, Tramoy 2021 Seine estuary, Strokal 2023 MARINA-Plastics observation table; then
`data/reference/lit_candidates.csv` (L1 output: every candidate with status extracted / to_extract / rejected).
