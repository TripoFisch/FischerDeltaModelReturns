# Why is the 2022 acquisition calendar blank at all eight sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-recheck-20261229.html) · Field survey mapping · 2026-12-29 · completed

The 2022 source tile names provide dates even where the flight index returns no rows.

## Question

The 2020 USDA date index returned intersecting polygons, but every original 2022 request returned no rows. Does this follow from projecting an envelope, or can an independent tile name recover a date?

## Method

Keep all original responses. Query the same 2022 USDA layer using one multipoint request for the station centers in longitude and latitude. If necessary inspect CDFW primary image tile names for the fixed cutouts using at most eight extra requests. Retain the dates and uncertainty separately. A name may encode a mosaic or processing date. Do not merge neighboring location dates or infer an exact observation day from an unverified code.

## Measured

Use the year-specific service as year evidence only unless a unique source day is supported. A date token in a source tile name is a separate clue. Cap the entire imagery study at 48 requests including failures.

## Results

All eight projected 2022 date requests and an additional geographic multipoint request returned no matches. The cause remains unresolved.

Eight CDFW metadata requests returned one to four primary tiles per square. Their acquisition tokens agree within each square. The dates range from June 14 to July 17. All 45 requests stayed inside the 48-call limit.

## Physics

A source tile acquisition date supports the season of observation. Each mosaic can include imagery from multiple flight lines.

## Prediction

Date recovery is provenance and carries no independent prediction result.

## Decision

Keep the original misses and report the 2022 tile evidence separately from the 2020 flight index.

## Limitations

Sturgeon 2.1.3 internal work at locations implicated in the earlier survey-identity study. Use only public, bounded 2020 and 2022 aerial subsets and the 2017–24 field measures already studied. No reserved dates or 2025 data. No forecast gains or changes to production. An aerial photograph cannot reveal the bed, velocity, flow sign, a crossing beneath a bridge, or a flood pathway's connectivity at another stage. Treat visible water and survey offsets as independent diagnostic evidence. No source imagery in the public repository.

The numerical tests are isolated research only. No production change. These are historical measurements of spatial agreement. Public imagery statistics are derived from USDA NAIP via the California Department of Fish and Wildlife under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the 2020 and 2022 USDA NAIP subsets. Follow the offline instructions, then run python -B verify_flights.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-recheck-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-aerial-recheck-20261229.json)
