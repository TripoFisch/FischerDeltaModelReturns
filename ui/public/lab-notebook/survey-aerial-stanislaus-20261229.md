# Is the long Stanislaus survey offset mappable within the model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-stanislaus-20261229.html) · Field survey mapping · 2026-12-29 · completed

The exceptional 79 km offset remains inside the Stanislaus model but crosses its downstream gauge.

## Question

The release boundary uses a station with a 79,248-metre reported downstream offset. Is this a repeatable placement or a distinct unsupported record?

## Method

Compare the location of 11302000 with its modeled release reference and the supported chain length. Preserve all raw distances, units, dates, directions and measurement counts in the isolated analysis, but publish only aggregate location evidence. Inspect local imagery and the distribution of other station offsets. Do not shorten, flip, convert to another unit or discard a field distance to make it fit.

## Measured

Keep every location in the results. Require consistency in two dated images and sensitivity to independent thresholds before treating a visible feature as persistent. Retain every unresolved date, crossing and field offset. No geometry adjustment on aerial evidence alone. Require a separately confirmed flow path and independent hydrometric test before a model decision.

## Results

The USGS point below Goodwin Dam is the configured reference for release flow from Orange Blossom Bridge. The local imagery shows a wooded river corridor and pronounced shadows. None of 13 in-model field offsets are in the cutout.

The largest reported offset is 79,248 m compared to 6,096 m for the next largest. It exceeds the 66,705.5 m Ripon location but remains within the 90,693.3 m modeled length. One row is upstream of the origin and one lacks direction.

## Physics

The deliberate release proxy differs from the physical position of the OBB sensor. A large field offset alone cannot locate either site or diagnose a units error.

## Prediction

The marker test applies to the USGS location below the dam, without estimating release or heat transport.

## Decision

Retain the raw offset and require independent evidence before moving or excluding it.

## Limitations

Sturgeon 2.1.3 internal work at locations implicated in the earlier survey-identity study. Use only public, bounded 2020 and 2022 aerial subsets and the 2017–24 field measures already studied. No reserved dates or 2025 data. No forecast gains or changes to production. An aerial photograph cannot reveal the bed, velocity, flow sign, a crossing beneath a bridge, or a flood pathway's connectivity at another stage. Treat visible water and survey offsets as independent diagnostic evidence. No source imagery in the public repository.

The numerical tests are isolated research only. No production change. These are historical measurements of spatial agreement. Public imagery statistics are derived from USDA NAIP via the California Department of Fish and Wildlife under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the 2020 and 2022 USDA NAIP subsets. Follow the offline instructions, then run python -B verify_flights.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-stanislaus-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-aerial-stanislaus-20261229.json)
