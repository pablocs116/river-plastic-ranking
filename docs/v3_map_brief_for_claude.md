# Brief for Claude (claude.ai): interactive world map of measured river plastic vs global models

Paste everything below the line into a new claude.ai chat and attach these two files:

- `results/map/v3_map_units.csv` (63 rows): the rivers used to test the models
- `results/map/v3_map_other_sites.csv` (87 rows): other measured sites, for a grey background layer

Regenerate both with `.river-env/bin/python scripts/v3_export_map_data.py` after any database change.

---

Build me an interactive artifact: a world map of rivers where plastic flux has been **measured**. Colour each
river by how far two global models are from the measurement, and let me click a river to read why it
looks the way it does. Use only the two attached CSV files. Do not invent rivers, numbers or explanations.

## Context (shown in the artifact as a short intro, in plain English)

- The data come from my harmonised database of measured river macroplastic fluxes (V3). It is a working copy that
  includes data added after the published version v3.0.0 (Zenodo, doi 10.5281/zenodo.24983625).
- Each point is one "analysis unit": one measurement campaign on one river, matched to the river outlet
  of the global models.
- The two models are Meijer et al. (2021, Science Advances) and Lebreton et al. (2017, Nature Communications). Both
  estimate how much plastic each river emits to the sea (tonnes per year).
- **The ratio is not pure model error.** On the same river, visual counts from bridges come out 4-40x lower than
  nets or traps (Saigon 13x, Danube ~40x, Rhine 4x; mean 1.1 dex). So part of every ratio is the measurement method. The artifact must say this
  near the legend, not only in a footnote.

## The data

`v3_map_units.csv`, one row per point:

| column | meaning |
|---|---|
| `river`, `country`, `lat`, `lon` | where (the mean of the measurement sites of that unit) |
| `campaign`, `source_key`, `obs_ids` | which study and observations |
| `method_class` | surface_visual, camera, collection_surface (boom/trap catch), full_width_net, multi_depth, surface_net, unknown |
| `tier` | data quality: A weighed full-year, B converted or partial-year, C short campaign or extrapolated |
| `censored` | True = device catch, a lower bound (the true flux is at least this) |
| `europe`, `dist_to_mouth_km`, `upstream_area_frac` | context |
| `obs_t_yr`, `meijer_t_yr`, `lebreton_t_yr` | measured and modelled flux, tonnes per year |
| `log10_obs_over_meijer`, `log10_obs_over_lebreton` | log10(measured / model): 0 = agreement, −1 = model 10x too high, +1 = model 10x too low |
| `meijer_verdict`, `direction` | ready-made labels |
| `note` | plain-language explanation of the point (show it verbatim in the detail panel) |

`v3_map_other_sites.csv`: measured sites not in the model test, with `why_not_in_test` (item counts only,
not matched to a model outlet, or a variant of a point already shown).

## What to build

1. **World map** of the whole globe (Robinson or Natural Earth projection), with light land and no clutter. Use d3 with
   the `world-atlas` TopoJSON (`countries-110m.json`). If the map file cannot be loaded, still show the points
   on a plain lat/lon frame with a graticule. Don't fail silently.
2. **Points coloured by `log10_obs_over_meijer`** with a *diverging* scale. Use two hues and a neutral grey at 0;
   no rainbow. Clip it at ±2.5:
   - one hue = model above the measurement (negative values)
   - the other hue = model below the measurement (positive values)
   Legend with ticks at −2, −1, 0, +1, +2, labelled "model 100x too high … agreement … model 100x too low".
3. **Toggle Meijer / Lebreton.** Switch the colour field to `log10_obs_over_lebreton`. Lebreton is missing for one
   unit (Douro: the model gives 0); show it hollow with "no model value".
4. **Second visual channel, not colour alone:**
   - marker shape = method family: visual counting (surface_visual, camera) vs. nets, traps and devices (the rest)
   - hollow ring = `censored` (lower bound)
   The legend explains both.
5. **Grey background layer** from `v3_map_other_sites.csv`: small grey dots, toggle on/off, with a tooltip showing the
   river and `why_not_in_test`.
6. **Hover tooltip:** river, country, measured vs model in t/yr, and the ratio as "Nx higher/lower".
7. **Click → detail panel** (side panel, or bottom sheet on a narrow screen):
   - river, country, campaign, method, tier
   - measured t/yr, Meijer t/yr, Lebreton t/yr
   - the two ratios in words
   - the `note` text verbatim
   - a mini bar on a log axis comparing measured, Meijer and Lebreton
   Show every unit of the same river together: Saigon, Danube, Rhine and Citarum have several campaigns, and the
   spread between them is the point.
8. **Filters in one row above the map:** method family, tier, region (Europe / outside Europe), "hide lower bounds".
9. **"Read more" expandable sections** (collapsed by default), with only the facts below:
   - *Why the ratio is not model error alone:* same-river differences between methods. Saigon: counts 527 vs nets
     6,966 t/yr. Danube: counts 1.8 t/yr at the mouth, multi-depth nets 9.5 at Isaccea, surface nets 570 at Galati.
     Rhine: counts 8.6 vs nets and traps 30–41 t/yr. These numbers are in the CSV; compute them from it, don't
     hard-code them.
   - *Biggest disagreements:* list the 5 most negative and the 5 most positive `log10_obs_over_meijer` with their notes.
   - *Lower bounds:* device catches (hollow rings) only say the flux is at least this much.
   - *About the data:* a working copy that extends v3.0.0 (doi above). One point per campaign per river.
10. **Table view** (a tab or toggle) of all 63 units, sortable by any column. It is the accessible fallback to the map.

## Style

- Calm and scientific. One sans-serif font; recessive grid and borders; text in dark grey, never in the
  series colour.
- Points ~8 px with a thin white ring so overlaps stay readable. Jakarta, Rotterdam and Ho Chi Minh City have
  several points close together, so add zoom and pan or a small offset on hover.
- Light mode by default. If you add dark mode, pick its colours separately, not by inverting.
- Title: "Measured river plastic vs. global models". Subtitle: "63 river campaigns, 25 countries, colour =
  measured / modelled (log scale)". Check the numbers in the subtitle against the CSV and fix them if they differ.

## Don't

- Don't call any model "wrong" or "right" for a river. Use "above" or "below" the measurement.
- Don't extrapolate to rivers without measurements, and don't add rivers or data from memory.
- Don't fit regression lines; this artifact is for exploring, not testing.
