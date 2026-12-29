# How much physical distance does cross-channel motion add at unseen sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-transfer-distortion-20261229.html) · Independent river geometry · 2026-12-29 · completed

The locked path preserves topology at every new location while individual pixel moves distort length.

## Question

The first study excluded methods that lengthened some reaches by more than 50%. Can the retained center optimizer avoid moving a path backward or repeatedly switching branches?

## Method

Repeat all existing path tests for nonpositive or backward steps, shifted endpoints, change in length, extra crossings and sharp local bends at each of six windows. Quantify how many points can be closer to water on a path that fails physical continuity. Keep all disqualified methods visible. Compare candidate displacement with the scale of the field widths where available.

## Measured

Require zero new self-crossings or reverse or zero steps, unchanged fixed endpoints, and absolute length change below 10% for each window. Do not use a geometry pass as proof of superior flood or tracer travel time.

## Results

The center method has no added self-crossings, zero or backward steps, or moved endpoints. Its largest length increase is 4.12% at Ripon with peak lateral displacement 50 m.

Nearest wet pixels would lengthen Ripon by 19.2%. Local chord midpoints would add 27.6% there and exceed 10% at Keswick and Fair Oaks. The smoothed and coupled paths pass.

## Physics

Longitudinal continuity limits artificial detours. Fitting surface water still cannot identify the active thread beneath cover.

## Prediction

This is a constraint check. Passing it supplies no evidence of a better travel time.

## Decision

Preserve the geometry constraints and reject unconstrained alternatives even when their pixel scores improve.

## Limitations

Sturgeon 2.1.3 offline research. Use previously studied 2017–24 USGS field snapshots and predefined new local 2020 and 2022 NAIP subsets via the same official California Department of Fish and Wildlife service. No new continuous flow series, 2025 or protected case. Only the new photographic windows test spatial transfer. The field record is already development evidence. Separate the image alignment, time sensitivity and actual field errors. Publish no raw photographs or individual survey histories. No production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. The derived spatial evidence comes from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the original and new image subsets. Follow the offline instructions, then run python -B verify_transfer.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-transfer-distortion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-transfer-distortion-20261229.json)
