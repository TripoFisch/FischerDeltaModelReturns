# Do the model channel axes actually intersect visible water near the gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-align-20261229.html) · Field survey mapping · 2026-12-29 · completed

Most of the available modeled river lines are near visible water, with a pronounced exception at Wheatland.

## Question

A fixed gauge may lie on a bank even when a model axis passes down the middle. Can mapped surface water distinguish a station reference from the modeled channel path?

## Method

Use near-infrared and green bands in the 2020 and 2022 scenes. Compare normalized green minus infrared to thresholds −0.10, 0 and +0.10 and exclude no-data pixels. Check marker distance to coherent water, the model axis at registered chainage and evenly spaced points along each available model axis within 400 metres of the station. Keep off-axis tributaries separate. Record distances and support within 5, 15 and 30 metres. Look at the source imagery separately for tree cover, bridge decks, shadows, gravel bars and other classification limitations.

## Measured

Keep every location in the results. Require consistency in two dated images and sensitivity to independent thresholds before treating a visible feature as persistent. Retain every unresolved date, crossing and field offset. No geometry adjustment on aerial evidence alone. Require a separately confirmed flow path and independent hydrometric test before a model decision.

## Results

At the primary threshold 344 of 405 samples in 2020 and 319 of 405 in 2022 lie within 15 m of retained water pixels. At 5 m the counts are 306 and 254, and at 30 m they are 371 and 353.

Changing the contrast threshold changes 15 m support to a range of 319–400 and 297–399. Seven gauge axes are represented. Forty-one points use upstream extrapolation and the two creek gauges have no local axis.

## Physics

A summer water contrast responds to vegetation, shadows, shallow bars and structures as well as surface water. Neighboring samples are correlated.

## Prediction

Moving the origin changes sample counts. The alternative totals do not constitute a paired gain.

## Decision

Retain the alignment diagnostics and require matched coverage before assessing any geometric correction.

## Limitations

Sturgeon 2.1.3 internal work at locations implicated in the earlier survey-identity study. Use only public, bounded 2020 and 2022 aerial subsets and the 2017–24 field measures already studied. No reserved dates or 2025 data. No forecast gains or changes to production. An aerial photograph cannot reveal the bed, velocity, flow sign, a crossing beneath a bridge, or a flood pathway's connectivity at another stage. Treat visible water and survey offsets as independent diagnostic evidence. No source imagery in the public repository.

The numerical tests are isolated research only. No production change. These are historical measurements of spatial agreement. Public imagery statistics are derived from USDA NAIP via the California Department of Fish and Wildlife under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the 2020 and 2022 USDA NAIP subsets. Follow the offline instructions, then run python -B verify_flights.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-align-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-aerial-align-20261229.json)
