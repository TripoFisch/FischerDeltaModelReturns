# Are the registered river distances anchored to the observed station?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-anchor-20261229.html) · Field survey mapping · 2026-12-29 · completed

Eight of 23 field markers lie over 300 m from their registered model coordinates.

## Question

A release defaults to zero while the stored geometry may start hundreds of metres from the USGS pin. The San Joaquin file also lists a station distance larger than its model length. Is the placement problem local or systematic?

## Method

Use all active registered release and main stations with a 2017–24 USGS marker. Compare registered distance, drawn river extent, routed extent and nearest continuous station projection using the project implementation. Report along-stream bias, transverse miss and actual distance between marker and model position separately. Distinguish routed from drawable extents. Include sites without field markers or multiple registry mappings. Compare the original and nearest hypothetical projection on the fixed aerial sample without modifying production data.

## Measured

Keep every station. Flag displacement over 100 m and over the current geometry builder's 300 m coordinate tolerance. A station may be on a bank. Treat alternate chainages only as diagnostic projections. No unreviewed repair or inferred gauge move.

## Results

Twelve exceed 100 m and eight exceed 300 m. Nine release or main references lack comparison markers. The nearest Wheatland axis is 10 m from the marker but 896 m farther along the river than its registered position.

Vernalis lies 1,495.1 m beyond the routed extent by registered distance. Ripon and Freeport project 2,336.1 m and 850.4 m upstream of their respective registered positions.

## Physics

Large longitudinal differences can coexist with small cross-channel distances. Release proxies, station siting and differing network distances must be separated.

## Prediction

Map distances cannot demonstrate a change in flow propagation or skill.

## Decision

Audit coordinate references, boundary extents and arrival times before trying a revised chain.

## Limitations

Sturgeon 2.1.3 internal work at locations implicated in the earlier survey-identity study. Use only public, bounded 2020 and 2022 aerial subsets and the 2017–24 field measures already studied. No reserved dates or 2025 data. No forecast gains or changes to production. An aerial photograph cannot reveal the bed, velocity, flow sign, a crossing beneath a bridge, or a flood pathway's connectivity at another stage. Treat visible water and survey offsets as independent diagnostic evidence. No source imagery in the public repository.

The numerical tests are isolated research only. No production change. These are historical measurements of spatial agreement. Public imagery statistics are derived from USDA NAIP via the California Department of Fish and Wildlife under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the 2020 and 2022 USDA NAIP subsets. Follow the offline instructions, then run python -B verify_flights.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-anchor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-aerial-anchor-20261229.json)
