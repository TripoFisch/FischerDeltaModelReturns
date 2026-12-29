# Can dated aerial imagery be matched to the suspect river sections?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-inputs-20261229.html) · Field survey mapping · 2026-12-29 · completed

Two dated aerial surveys cover all eight locations and the upstream Newman reference.

## Question

The earlier station audit identified six gauges with simultaneous named channel components plus two high-risk offset or area errors. Can comparable official survey-era imagery be obtained for all eight locations?

## Method

Query the 2020 and 2022 California Department of Fish and Wildlife four-band USDA NAIP services for small fixed areas around each prior station marker. Include the upstream Newman gauge in the same image. Query the same-year USDA acquisition index where available. Use year-specific service metadata, query identifiers, requested projected bounds, coordinate validity, dimensions, four-band coverage, blank pixels and hash receipts. Do not substitute current imagery. Preserve any failures and dates that cannot be uniquely determined.

## Measured

Require a valid registered source year and usable bands with coordinate alignment before a quantitative image score. Report the exact footprint-supported day only where unambiguous. No numerical score based on a visually chosen acquisition. Respect license and retain images separately.

## Results

The 16 California four-band NAIP subsets cover 960–3,600 m squares with 1–3 m sampling. All verified pixel bounds, dimensions, CRS, data type and coverage.

The initial 36 requests succeeded. Seven 2020 locations have one overlapping date each. Modesto spans two dates. The 2022 date layer initially returned no intersecting polygons.

## Physics

Aerial surveys can distinguish broad planform changes but do not resolve the exact submerged bed or the winter flood width.

## Prediction

These surfaces support geographic checks only. They cannot score flow or salt forecasts.

## Decision

Use both years and retain all failed date associations alongside the separate source-name check.

## Limitations

Sturgeon 2.1.3 internal work at locations implicated in the earlier survey-identity study. Use only public, bounded 2020 and 2022 aerial subsets and the 2017–24 field measures already studied. No reserved dates or 2025 data. No forecast gains or changes to production. An aerial photograph cannot reveal the bed, velocity, flow sign, a crossing beneath a bridge, or a flood pathway's connectivity at another stage. Treat visible water and survey offsets as independent diagnostic evidence. No source imagery in the public repository.

The numerical tests are isolated research only. No production change. These are historical measurements of spatial agreement. Public imagery statistics are derived from USDA NAIP via the California Department of Fish and Wildlife under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the 2020 and 2022 USDA NAIP subsets. Follow the offline instructions, then run python -B verify_flights.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-inputs-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-aerial-inputs-20261229.json)
