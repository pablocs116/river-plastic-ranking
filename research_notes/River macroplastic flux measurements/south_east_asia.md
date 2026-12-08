# River macroplastic flux measurements: South Asia and East Asia

Scope: India, Bangladesh, Pakistan, Sri Lanka, Nepal, China, Japan, South Korea, Taiwan, Hong Kong; 2014-2026; measured macroplastic fluxes (model estimates flagged separately).

Method note: about 20 web searches and fetches. Several key PDFs (Kataoka et al. 2026 RiSIM; Shin and Park 2020 Nakdong; Kataoka and Nihei 2020 Sci Rep) could not be read: the PDFs use CID-encoded fonts, and PMC/Nature served a bot check or login redirect. Their numbers are therefore NOT in these notes and are listed under Gaps. Nothing below was invented; values come only from abstracts or search snippets.

## Candidate table (one row per study x river)

| # | River | Country | Site | Period / days | Method class | Quantity & unit | Value (if found) | Size cutoff / coverage | DOI / URL | OA? | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Several Japanese rivers (fixed bridge cameras, 7 rivers in the training set) | Japan | Bridge-mounted cameras looking straight down; exact rivers and coordinates not retrieved | Includes ~4 months of flood events (exact dates not retrieved) | camera / AI counting (YOLOv8 + template-matching surface velocity + tracking) | Transport rate in items and mass (time unit not retrieved) | Validation vs in-situ visual counts r = 0.87. Daily-mean transport vs discharge r² = 0.36 (count) and 0.27 (mass). EGU26 poster: r = 0.91 (count), 0.80 (mass). Absolute fluxes not retrieved | Floating surface only; camera field of view (fraction of width not retrieved) | Kataoka et al., Water Research, [10.1016/j.watres.2025.124678](https://www.nature.com/nature-index/article/10.1016/j.watres.2025.124678); [author PDF](https://www.cee.ehime-u.ac.jp/~tkata/papers/kataoka2026_watres_risim.pdf) | Author PDF available | Best Japanese DIRECT measurement candidate. Validated by mark-release-recapture and visual observation in flood and non-flood conditions |
| 2 | Edo River (Noda Bridge) and Ohori River | Japan | Edo River at Noda Bridge | Video record (dates not retrieved); 2010 net campaign used for checking | camera (image processing: colour + template matching) plus collection with a 2.5 cm mesh net for verification | Area flux of floating macro-debris; annual load via L-Q rating | Anthropogenic share of netted debris ≈ 6% by weight (Nihei et al., net sampling). Annual values not retrieved | Floating macro-debris; net mesh 2.5 cm | Kataoka & Nihei 2020, Sci Rep, [10.1038/s41598-020-59201-1](https://www.nature.com/articles/s41598-020-59201-1) | Yes (Sci Rep) | The annual load comes from an L-Q extrapolation of measured flux, so it is a hybrid of measurement and rating curve. Mostly natural debris (vegetation); plastic is a minority |
| 3 | Edo River (Noda Bridge) | Japan | Noda Bridge | 2010 floods | surface_net (2.5 cm mesh) | Debris load, weight | ≈ 6% anthropogenic by weight (cited in row 2) | ≥ 2.5 cm | Nihei et al. (original reference not resolved; cited in [Kataoka & Nihei 2020](https://www.nature.com/articles/s41598-020-59201-1)) | ? | Probably a Japanese-language JSCE paper. Needs tracing |
| 4 | 4 Japanese rivers (flood events, 6 events) | Japan | not retrieved | Flood events | multi_depth water sampling (micro and meso only) | Load-discharge relationships | n/a | Micro and mesoplastics, NOT macro | Tanaka & Nihei 2026, Water Research ([TUS press release](https://www.tus.ac.jp/en/mediarelations/archive/20260210_4443.html)) | ? | EXCLUDE from the macro database. Useful only for flood L-Q shape |
| 5 | Nakdong River estuary | South Korea | Cross-section across the full river width near the estuary/barrage (coordinates not retrieved) | Three typhoons in autumn 2019 (Lingling, Tapah, Mitag) | multi-point cross-section sampling (van Emmerik 2018-style), extrapolated with hydrology | Daily, monthly and annual emission to the ocean | Not retrieved (snippet truncated) | > 5 cm | Shin & Park 2020, KESS conference abstract, [koreascience PDF](https://www.koreascience.kr/article/CFKO202033853726592.pdf) | Yes (PDF) but Korean | The only measured Korean macro flux found. Grey literature (conference abstract) |
| 6 | Nakdong River | South Korea | Debris released in the downstream reaches | 2014 | Satellite-tracked drifter buoys (pathways), not a flux measurement | Debris discharge | "~3,000 t of debris per year" (cited estimate, origin unclear; not plastic-specific) | n/a | Jang et al. 2014 ([pubmed 25979811 vicinity](https://www.pubmed.gov/25979811/); [agris record](https://agris.fao.org/search/en/records/65df9713b766d82b1802800a)) | ? | model_estimate / literature value. Do not use as a measured plastic flux |
| 7 | Nakdong River mouth | South Korea | Stations near the mouth | Before and after the 2012 rainy season | surface_net (manta trawl + hand net) | Concentration, not flux | n/a | Mostly micro; also styrofoam | Kang et al. 2015 ([pubmed 25979811](https://www.pubmed.gov/25979811/)) | ? | Concentration only. Exclude |
| 8 | Ganges basin (40 sites, India and Bangladesh) | India / Bangladesh | Land litter transects in 18 cities and villages | Pre- and post-monsoon 2019 | land litter transects (NOT a river flux) | Litter items per area; items per 1,000 people | 89,691 items recorded in 146 transects (NatGeo); > 75% plastic or multimaterial | n/a | Youngblood et al. 2022, ES&T 56:4029-4038 ([PubMed 35302757](https://www.pubmed.gov/35302757/); [PMC PDF](https://rcastoragev2.blob.core.windows.net/b33facb802c6e6491749576acbe3af6c/es1c04781.PMC8988931.pdf)) | Yes (PMC) | Sea to Source: Ganges macroplastic component. NOT a river flux |
| 9 | Ganges-Brahmaputra-Meghna (Bhola mouth) | Bangladesh | 10 sites from source to sea; flux computed at the Bhola mouth | 2019 pre- and post-monsoon; 120 samples | pump + mesh filter (microplastic) | particles/day | 1-3 billion microplastic particles/day to the Bay of Bengal | Microplastics only | Napper et al. 2021, Environ. Pollut., 10.1016/j.envpol.2020.116348 ([Plymouth news](https://www.plymouth.ac.uk/news/combined-flows-send-up-to-3-billion-microplastics-a-day-into-bay-of-bengal)) | ? | EXCLUDE (micro); concentration x discharge |
| 10 | Trombay creek and Malad creek (Mumbai) | India | Interceptor locations at the creeks | Cumulative to Sept 2026 | collection_surface (The Ocean Cleanup interceptors) | Tonnes of waste collected (cumulative) | 102 t (Trombay) + 17.5 t (Malad) = 119.5 t total; > 90% non-recyclable | Total waste, not plastic-only; capture efficiency unknown | [Free Press Journal](https://www.freepressjournal.in/mumbai/soon-waste-interceptors-on-mithi-river-as-the-ocean-cleanup-sign-mou-with-bmc-for-nine-new-sites); [TOC press release](https://theoceancleanup.com/press/press-releases/the-ocean-cleanup-deploys-mumbai-interceptors/) | Yes (news) | Lower bound only. Start dates needed to convert to t/yr. Creeks, not the Mithi itself. Three Mithi interceptors are planned under a BMC MoU |
| 11 | Mithi River (Mumbai) | India | BKC link and other BMC trash-boom sites | ~2022 onward | collection_surface (BMC trash booms; RiverRecycle collector) | Tonnes removed | Earth5R claims 11,100 t of waste including 4,440 t plastic (no date or method) | unknown | [earth5r.org](https://earth5r.org/?p=10515); [citizenmatters](https://citizenmatters.in/how-mumbai-most-polluted-river-is-being-cleaned-up/); [RiverRecycle release](https://www.sttinfo.fi/tiedote/69917051/riverrecycles-plastic-waste-collector-now-functional-in-mumbai-india?publisherId=69818725) | news | Unverified NGO claim. Likely includes dredging/manual cleaning. Not usable as a flux |
| 12 | Kelani River | Sri Lanka | mouth | n/a | model_estimate | t/yr | 2,721 t/yr (Meijer et al. 2021 model value, quoted by Plastic Bank profile) | n/a | [Plastic Bank river profile](https://rivers.plasticbank.com/rivers/kelani) | yes | MODEL. No measured macro flux found |
| 13 | Pearl River Delta, 8 outlets | China | 8 major outlets (Humen highest) | 2018, 5 dates | surface_net (manta) | particles/yr, mass/yr | Microplastics only (Humen highest) | Micro | Mai et al. 2019, ES&T 53:11810 ([PDF](https://cec.jnu.edu.cn/_upload/article/files/f3/d9/331f0d914518af9d047caf8594ec/a129d619-20ed-439a-87f1-ff19e90483a5.pdf)) | yes | EXCLUDE (micro); same sampling design could be checked for macro data |
| 14 | Pearl River Estuary | China / Hong Kong | Estuary (satellite) | Multi-year Sentinel-2 | remote sensing (floating marine macro-litter) | Detections over time | Peaks in March and September; "PRE river outlet remains relatively clean" | > Sentinel-2 pixel aggregates | Liang, De Leo & Wong, Cambridge Prisms: Plastics ([link](https://www.cambridge.org/core/journals/cambridge-prisms-plastics/article/multiyear-tracking-of-floating-marine-litter-from-satellite-images-in-the-pearl-river-estuary/F533E2B604E33315028D30E3205D8BAA)) | yes | Not a flux. Possible seasonality cross-check only |
| 15 | Upper Yangtze | China | Upper reaches (Three Gorges) | not retrieved | sampling (title says "(micro)plastic") | Plastic flux | Flux varied widely; the dam reduced peak transport; no significant discharge relationship | Mostly micro? (unclear whether macro is included) | [STOTEN 2022, S0048969722059861](https://www.sciencedirect.com/science/article/abs/pii/S0048969722059861) | no | CHECK the full text for a macro fraction |
| 16 | Chinese rivers (national) | China | basin-scale | n/a | model_estimate | g/s; n/m³ | 1.2-34,711 g/s across basins (macro + micro modelled) | n/a | "The Plastic Age", ES&T 2023 ([PMC10433511](https://pmc.ncbi.nlm.nih.gov/articles/PMC10433511/)) | yes | MODEL. Flag separately |
| 17 | Tamsui | Taiwan | mouth | n/a | model_estimate | t/yr | Listed in Lebreton et al. 2017 top-20 | n/a | [Lebreton 2017 (PMC5467230)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5467230) | yes | MODEL. No measurement found |

## South Asia: does any measured macroplastic river flux exist?

### Takeaway
I found NO peer-reviewed measured macroplastic flux for any South Asian river: not the Ganges/Hooghly, Brahmaputra/Meghna, Buriganga, Karnaphuli, Indus, Mithi, Yamuna, Adyar/Cooum, Kelani or Bagmati. The Sea to Source: Ganges expedition measured microplastic flux (particles/day) and land litter, but no river macroplastic flux. The only quantitative macro data are cumulative interceptor catches in Mumbai creeks: total waste, with unknown capture efficiency and start dates. They can serve at best as a lower bound.

### Cited Findings
- Sea to Source: Ganges (2019) estimated that the Ganges-Brahmaputra-Meghna could carry 1-3 billion microplastic particles/day into the Bay of Bengal. The estimate is concentration at the Bhola mouth x discharge, from 120 samples at 10 sites by pump and mesh filter (Napper et al. 2021, Environ. Pollut., 10.1016/j.envpol.2020.116348) — [Plymouth University](https://www.plymouth.ac.uk/news/combined-flows-send-up-to-3-billion-microplastics-a-day-into-bay-of-bengal)
- The expedition's macroplastic component was 146 litter transects in 18 cities and villages, with 89,691 littered items recorded. These are land litter counts, not a river flux — [NatGeo key findings](https://news.nationalgeographic.org/sea-to-source-ganges-expedition-team-releases-key-findings/) (page could not be fetched; figures via search snippet)
- Youngblood et al. 2022 (ES&T 56:4029-4038) surveyed 40 Ganges-basin sites pre- and post-monsoon with litter transects plus point-of-sale audits. Over 75% of litter was plastic or plastic-containing, and there was no significant seasonal difference in litter density — [PubMed 35302757](https://www.pubmed.gov/35302757/)
- A National Geographic magazine article gives an outflow figure for the Ganges ("more than 6,000 ..."), but the snippet was truncated and the unit could not be confirmed — [NatGeo magazine](https://www.nationalgeographic.com/magazine/article/can-india-clean-up-its-holiest-river-feature)
- The Ocean Cleanup interceptors in Mumbai had collected 119.5 t of waste by Sept 2026 (Trombay 102 t, Malad 17.5 t), over 90% non-recyclable. Three Mithi interceptors are planned under a BMC MoU (nine new sites in total) — [Free Press Journal](https://www.freepressjournal.in/mumbai/soon-waste-interceptors-on-mithi-river-as-the-ocean-cleanup-sign-mou-with-bmc-for-nine-new-sites); [The Ocean Cleanup](https://theoceancleanup.com/press/press-releases/the-ocean-cleanup-deploys-mumbai-interceptors/)
- Earth5R claims 11,100 t of waste, including 4,440 t of plastic, removed from the Mithi, with no date or method given — [earth5r](https://earth5r.org/?p=10515)
- BMC trash booms existed on the Mithi (Bandra-Kurla complex link) by 2022 — [Free Press Journal](https://www.freepressjournal.in/amp/mumbai/mumbai-trash-boom-to-be-installed-to-unclog-mithi-river)
- Bangladesh (Karnaphuli, Buriganga): only microplastic concentrations exist (e.g., Buriganga 26.98-374.84 MPs/L in the dry season). A Karnaphuli study explicitly calls for long-term monitoring to determine the river's flux to the Bay of Bengal — [Sci Rep 2022, s41598-022-12296-0](https://link.springer.com/10.1038/s41598-022-12296-0); [RSC Environ Sci Adv 2025](https://pubs.rsc.org/en/content/articlehtml/2025/va/d4va00370e)
- Kelani: the only flux value found is the Meijer 2021 model value (2,721 t/yr, rank #31), quoted by a secondary profile — [Plastic Bank](https://rivers.plasticbank.com/rivers/kelani)
- The van Calcar & van Emmerik (2019) 24-site visual-count study (seven European and Asian countries) reports items/hour. Its Asian sites are named in snippets as Indonesia and Vietnam, not South Asia — [ERL 2019](https://iopscience.iop.org/article/10.1088/1748-9326/ab5468)

### Inferences
- South Asia remains a true data gap for measured macroplastic flux. It is not merely a gap in the Meijer calibration set.
- Interceptor catches (Mumbai, possibly others) are a "collection_surface" lower bound. They are only usable with deployment dates, the fraction of river width covered and plastic share, and none of these were found.

### Gaps
- No search hit for Indus, Yamuna, Adyar/Cooum or Bagmati macroplastic flux. Possible grey sources not checked: Indian CPCB/NMCG reports; WWF-Pakistan; the IUCN/UNEP "plastic hotspotting" reports for India and Sri Lanka; Bangladesh ESDO reports.
- The NatGeo Ganges outflow number (truncated "more than 6,000 ...") is unverified.
- Mumbai interceptor deployment dates were not found, so a t/yr rate could not be derived.

## China: measured floating macroplastic fluxes

### Takeaway
I found no measured floating macroplastic flux (visual counts, nets or interceptors) for the Yangtze, Pearl, Haihe, Minjiang or Jiulong rivers. Chinese river "flux" literature is almost entirely microplastic, mostly manta-net concentration x discharge. Macroplastic estimates for China are modelled.

### Cited Findings
- Pearl River Delta: 8 outlets were sampled on 5 dates in 2018 with a manta trawl before low tide to get net flux. The data are microplastic only; Humen had the highest annual number and mass — [Mai et al. 2019 ES&T](https://cec.jnu.edu.cn/_upload/article/files/f3/d9/331f0d914518af9d047caf8594ec/a129d619-20ed-439a-87f1-ff19e90483a5.pdf)
- Pearl River Estuary floating macro-litter has been tracked by Sentinel-2. It peaks in March and September, and the river outlet is "relatively clean" — [Cambridge Prisms: Plastics](https://www.cambridge.org/core/journals/cambridge-prisms-plastics/article/multiyear-tracking-of-floating-marine-litter-from-satellite-images-in-the-pearl-river-estuary/F533E2B604E33315028D30E3205D8BAA)
- Upper Yangtze "(micro)plastic" transport: flux varied widely, the Three Gorges Dam reduced peak transport, and there was no significant relationship with discharge. The authors note that few studies measure river transport flux — [STOTEN 2022](https://www.sciencedirect.com/science/article/abs/pii/S0048969722059861)
- Middle and lower Yangtze microplastics: authors argue that flux to sea should be measured by long-term monitoring at the tidal limit — [UM impact record](https://umimpact.umt.edu/en/publications/occurrence-and-fate-of-microplastic-debris-in-middle-and-lower-re/)
- A national model gives 1.2-34,711 g/s of plastic flux across Chinese basins (macro + micro). This is a MODEL — [ES&T 2023 "The Plastic Age"](https://pmc.ncbi.nlm.nih.gov/articles/PMC10433511/)

### Inferences
- If Chinese macro data exist, they are likely in Chinese-language journals (e.g., visual surveys of floating garbage at Three Gorges or Gezhouba dam-front collection, which are routinely reported in tonnes/yr). These would be "collection_surface" data and need a CNKI search.

### Gaps
- No English-language visual or net macroplastic flux found for Haihe, Minjiang or Jiulong.
- Three Gorges reservoir floating-debris clean-up tonnages (a potential collection_surface source) were not searched.
- Whether the upper-Yangtze STOTEN paper reports a macro size class is unconfirmed (paywalled).

## Japan: direct macroplastic flux measurements

### Takeaway
Japan has the strongest DIRECT measurement programme in the region. The Kataoka (Ehime) and Nihei (Tokyo Univ. of Science) groups monitor floating macro-debris with fixed bridge cameras plus net validation: Edo River at Noda Bridge (net, 2.5 cm mesh), image-processing flux (Kataoka & Nihei 2020), and the RiSIM YOLOv8 camera system (Kataoka et al., Water Research 2025/26). Results are reported as items and mass per time, with annual loads via load-discharge (L-Q) curves. I could not extract the actual flux numbers.

### Cited Findings
- RiSIM (DOI 10.1016/j.watres.2025.124678) combines template-matching surface velocity, YOLOv8 detection/classification and tracking. It outputs transport in both number and mass, and was validated by mark-release-recapture and in-situ visual observation (r = 0.87) in flood and non-flood conditions over ~4 months. Daily-mean transport vs discharge: r² = 0.36 (count), 0.27 (mass) — [Nature Index record](https://www.nature.com/nature-index/article/10.1016/j.watres.2025.124678); [EurekAlert](https://www.eurekalert.org/news-releases/1102503)
- The EGU26 abstract reports RiSIM reliability in Japanese rivers (r = 0.91 count; 0.80 mass), says evaluation so far is "exclusively within Japan", and describes a test in an Indonesian urban river — [EGU26-16067](https://meetingorganizer.copernicus.org/EGU26/EGU26-16067.html)
- Kataoka et al. 2024 (Frontiers in Earth Science) trained YOLOv8 instance segmentation on 7,356 images from fixed bridge cameras on seven rivers — [Frontiers](https://www.frontiersin.org/articles/10.3389/feart.2024.1427132/full)
- Kataoka & Nihei 2020 (Sci Rep 10:2198) estimated debris area flux from river-surface video. Detection was verified against debris netted on the Edo River. A companion study related flux to discharge (L-Q) to estimate annual loads for the Edo and Ohori rivers, consistent with 2010 net data. Nihei et al.'s net sampling at Noda Bridge (2.5 cm mesh) found anthropogenic debris ≈ 6% by weight of total floating debris — [Sci Rep 2020](https://www.nature.com/articles/s41598-020-59201-1) (via search snippet)
- Ota, Kataoka, Yoshida & Nihei 2021 (JSCE B1) used CNN/YOLO to estimate the area and type of floating macroplastics; adding flood-condition training data improved accuracy — [J-STAGE](https://www.jstage.jst.go.jp/article/jscejhe/77/2/77_I_901/_article/-char/en)
- Tanaka & Nihei 2026 (Water Research) sampled 4 rivers during 6 flood events. This covers micro and mesoplastics only, not macro — [TUS release](https://www.tus.ac.jp/en/mediarelations/archive/20260210_4443.html)

### Inferences
- The Japanese camera data are the most promising East Asian entries for the database, but they are mostly not at river mouths (bridges inland). Annual values depend on L-Q extrapolation, so they should be marked "measured + rating-curve extrapolation".
- Japanese floating debris is dominated by natural material (anthropogenic share ~6% by weight at Noda Bridge), so plastic-specific mass must be taken from class-resolved outputs.

### Gaps
- Absolute flux values (items/day, kg/day, t/yr) and river names/coordinates for RiSIM and Kataoka & Nihei 2020 were not retrieved. The PDF was unreadable and the PMC/Nature pages were blocked. The author PDF is at https://www.cee.ehime-u.ac.jp/~tkata/papers/kataoka2026_watres_risim.pdf and should be read manually.
- The original Nihei et al. net-sampling reference (2010 Edo floods) was not identified.

## Korea, Taiwan, Hong Kong: river mouth litter flux

### Takeaway
Korea has one measured macroplastic emission estimate: Shin & Park 2020, Nakdong estuary, cross-sectional sampling of >5 cm items during three 2019 typhoons, extrapolated to annual emission. It is grey literature, and its numbers were not retrieved. A widely cited "Nakdong ≈ 3,000 t debris/yr" figure is not a plastic-specific measurement. I found no measured river-mouth macroplastic flux for Taiwan or Hong Kong; Taiwan's Tamsui appears only in model rankings.

### Cited Findings
- Shin (K-water) & Park (Konkuk Univ.) 2020 sampled cross-sectional macroplastic (>5 cm) transport across the Nakdong width during typhoons Lingling, Tapah and Mitag (autumn 2019). They extrapolated with hydrology to daily, monthly and annual emissions; the figures were not visible — [KoreaScience PDF](https://www.koreascience.kr/article/CFKO202033853726592.pdf)
- Nakdong is cited as discharging ~3,000 t of debris/yr. This is general debris; the buoy-tracking study on pathways is Jang et al. 2014 — [agris](https://agris.fao.org/search/en/records/65df9713b766d82b1802800a)
- Nakdong mouth manta/hand-net sampling, before and after the 2012 rainy season, gives concentrations only (Kang et al. 2015) — [PubMed 25979811](https://www.pubmed.gov/25979811/)
- Nakdong microplastics (>20 µm) annual load: 53.3-118 t/yr in 2017 (Eo et al. 2019, Water Research). Micro only — [KIOST](https://sciwatch.kiost.ac.kr/handle/2020.kiost/23460)
- Hong Kong: macroplastic (>25 mm) stranding studies in channelized rivers and on beaches. No flux values were found in the snippets — [HKU hub](https://hub.hku.hk/handle/10722/263461)
- Tamsui (Taiwan) appears in Lebreton et al. 2017's top-20 modelled rivers — [PMC5467230](https://pmc.ncbi.nlm.nih.gov/articles/PMC5467230)

### Inferences
- The Korean Ministry of Oceans and Fisheries / KOEM run national marine-debris monitoring, including river-mouth litter "inflow" surveys. These may hold data, but they were not found in English searches.

### Gaps
- The Shin & Park numeric results. The PDF is Korean and font-encoded, so it could not be extracted.
- Han River (Seoul), Geum and Yeongsan estuary-barrage debris collection tonnages (collection_surface) were not searched.
- No Taiwan (Tamsui, Kaoping) or Hong Kong (Shing Mun) flux measurements were found.

## Mass vs items; full-year vs snapshot (cross-cutting)

### Takeaway
None of the candidates gives a clean, measured, full-year macroplastic mass flux at a river mouth. The data types found are:
- **Japan RiSIM / Kataoka-Nihei:** items + mass, continuous camera records over months, annualised via L-Q.
- **Korea Nakdong (Shin & Park):** event-based (typhoon) snapshots extrapolated to annual.
- **Mumbai interceptors:** cumulative mass of total waste, multi-year, partial width.
- **Ganges:** microplastic particles/day (snapshot, two seasons) and land litter counts.
- **China:** microplastic particles or mass per year (snapshots x discharge).
- **Kelani, Tamsui and China national:** model estimates only.

### Cited Findings
- RiSIM reports both quantity and mass — [Nature Index](https://www.nature.com/nature-index/article/10.1016/j.watres.2025.124678)
- Shin & Park: daily, monthly and annual extrapolation from 3 typhoon events — [KoreaScience](https://www.koreascience.kr/article/CFKO202033853726592.pdf)
- Mumbai interceptors report cumulative tonnes — [Free Press Journal](https://www.freepressjournal.in/mumbai/soon-waste-interceptors-on-mithi-river-as-the-ocean-cleanup-sign-mou-with-bmc-for-nine-new-sites)
- Ganges flux is particles/day from two seasonal campaigns — [Plymouth](https://www.plymouth.ac.uk/news/combined-flows-send-up-to-3-billion-microplastics-a-day-into-bay-of-bengal)

### Inferences
- For the harmonised database, the realistic additions from this region are: (a) Japanese camera-based rivers (Edo and the RiSIM sites), after reading the full texts; (b) the Nakdong (Shin & Park), tagged low-confidence grey literature; (c) Mumbai creek interceptors as a lower bound only. South Asia would still have zero calibration-grade measured macro fluxes.

### Gaps
- The full texts of RiSIM, Kataoka & Nihei 2020 and Shin & Park 2020 must be read manually to fill the value columns.
