---
title: "Workstream S: river-size-dependent item mass (pre-registration)"
date: 2026-12-12
status: FROZEN 2026-12-12 ~10:20 UTC, before any discharge value was attached to a reference row and before any fit.
blind: no Meijer 2021 / Lebreton 2017 value or model column is used to collect, fit or select. DISCLOSED PRIOR KNOWLEDGE:
  the motivation comes from the U3 Tobit review (results/v3_U3_tobit_review.md): with B1 (17.1 g) the 19 item units sit
  ~0.19 dex lower per decade of river size relative to Meijer. That number is NOT used anywhere below; the rule is
  calibrated only on external count+weight pairs (Workstream B reference set v2).
---

# 0. Question
Does the mean mass of a visible surface plastic item depend on river size? If yes, B1 (a constant 17.1 g)
under-converts large rivers and over-converts small ones. Mechanism hypotheses (stated before looking):
larger/heavier objects (bottles, containers, large film) survive longer reaches and are carried by larger rivers;
small urban channels carry many small fragments/wrappers. Expected sign: gamma > 0. A size effect in the depth
correction (E, R_mass) is a separate hypothesis (section 5).

# 1. Data
- Reference rows: `workstreamB/item_mass_reference_v2.csv`, class = primary (50 rows / 21 studies), unchanged QC (B A1/A2).
- Covariate: **Q = long-term mean annual discharge (m3/s) at or nearest to the sampling site**, from gauge records or
  the river literature (GRDC-type station means, national agencies, study site descriptions). One value per row.
  Tidal/delta sites: freshwater discharge of the branch sampled (e.g. Hau branch ~ share of Mekong). Urban canals /
  stormwater channels without a gauge: order-of-magnitude estimate from catchment area x runoff, flagged `q_quality=low`
  (+0.5 dex input sd). Values compiled for reference rows AND for the 19 target item units in the same pass, from the
  same kind of source, before any fit. Model discharge from MERIT/Meijer is NOT used.
- Width is not used (fewer published values); emission is not used (it is the model being tested).

# 2. Families
Notation as in B prereg §3 (study-level random-effects meta-regression, REML, same code). x = log10(Q / 100).
Study x = mean of its rows' x (log).
- **S0** = B1 v2 (constant), baseline.
- **S1**: y = mu + gamma * x + u_s.
- **S2**: y = mu + gamma * x + beta1 * log10(cut/2.5) + u_s (controls gear cut-off, because the heavy Cordova nets have 5 cm mesh).
Diagnostic (not for selection): within-study slope gamma_w from rows of studies that sample >= 2 rivers of different size
(row level, study fixed effects, weights log n).

# 3. Validation and selection (frozen)
LOSO by study, same scores as B §4 (MdAE, x2, x3, bias, 90 % coverage; scores averaged within study, medianed across studies).
**S1 or S2 replaces B1 only if all hold:** (i) LOSO MdAE lower than B1 by >= 0.05 dex; (ii) within-x3 share not lower;
(iii) gamma > 0 with its 90 % CI (full-data fit) excluding 0. If both S1 and S2 qualify, the lower MdAE wins.
Otherwise **B1 stays** and the size dependence of the 85-unit sensitivity is reported as unexplained by item mass.
No other covariate (region, gear type, income) is added in this workstream.

# 3b. Model-free external check (secondary, frozen before fitting)
`workstreamC/combined_U3_paired.csv` holds outfalls with both an item-derived and a weighed flux (no model values).
After the rule is frozen: recompute diff = log(items-derived) - log(weighed) with S and with B1; report the slope of
diff vs x and the spread. This does not select anything (disclosed: one row, Saigon -0.75 dex with B1, was seen
while locating files). For units with several rows, the unit shift = mean over rows of log10(m_S(Q_row)/17.14).

# 4. Application and unblinding
Only after the selected rule is written to `S_final_rule.md`: apply it to the 19 item units (m_item per unit from its Q),
re-run the U3 Tobit (85 units) with S instead of B1, report slope and offset for both. Main result stays the 66-unit one.
No parameter is revisited after unblinding.

# 5. Depth correction vs size (E)
Mass-by-layer rivers available: Waal, IJssel (R_mass ~1.5), Mekong (1.004). E prereg needs >= 4 mass rivers to fit E1/E2a;
with 3 a size-dependent R_mass is not identifiable and is only reported descriptively.

# 6. Change log
- 2026-12-12: frozen as written.
