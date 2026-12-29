# How much real cross-section evidence exists at Bay watershed gauge locations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-sources-20261229.html) · Field hydraulics · 2026-12-29 · completed

Five of the 35 registered USGS survey sites returned no measurements in the bounded 2017–24 interval.

## Question

Do all gauges fitted by the power-law geometry actually have recent, usable field measurements, and which gauges share one survey?

## Method

Derive the registered station list from the current region and compare with the preceding physical-model audit. Query the public USGS channel measurements collection once per distinct shape site with an explicit 2017–24 UTC bound. Cap at 42 anonymous calls including retries and 4 MB per response. Retain response status, request URL, metadata, exact times and checksums separately from Git. Count all returned, missing and unsupported visits, without inventing unavailable fields. Do not borrow from another station for a measured skill comparison.

## Measured

Only complete public agency responses with matching identifiers, chronology, units and pagination qualify. No fallback to a live runner, hidden cache or withheld dates.

## Results

All 35 anonymous requests succeeded without retries. The service returned 2,066 channel measurement rows from 30 sites. Matching the earlier register gave 42 place references for these 35 distinct sites across 15 river reaches.

No bounded survey was returned for 11272500, 11308900, 11323500, 11336000 or 11407150. One of those is the Gridley reference on the Feather River. The wider archive or another agency may have older information.

## Physics

An empty historical selection establishes a gap in these inputs only. A site name alone cannot establish the available section geometry.

## Prediction

There is no accuracy score for a missing section. Keep the unsupported sites in the coverage denominator.

## Decision

Preserve the exact 35 receipts and source bodies separately. Look for an actual measured Feather profile before assigning a replacement.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-sources-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-sources-20261229.json)
