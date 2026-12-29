# Does the shallow obstacle-flow result from a physical flume transfer to the Bay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-obstacle-20261229.html) · Field hydraulics · 2026-12-29 · completed

The shallow-flume depth law did not transfer directly to the Bay survey network.

## Question

The Tsinghua tests suggested depth may scale with unit discharge to a power closer to 0.4 than 0.6. Does any of that carry into channels whose widths change with flow?

## Method

Keep the registered width estimate unchanged. Calibrate only a depth coefficient at each gauge using measured log depth and measured unit discharge with a fixed 0.4 or 0.6 exponent. Also test a neutral exponent of 0.5. Predict depth using flow divided by the predicted width. Separately repeat with measured target width only as an explicitly unavailable diagnostic. Reconstruct area and speed from the same cross section. No obstacle or rapid label without geometry.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

The 0.4 depth exponent raised 2023 and 2024 area log errors to 0.383 and 0.392, against 0.300 and 0.362. A Manning exponent of 0.6 reached 0.392 and 0.413. The midpoint gave 0.368 and 0.390.

Even supplying unavailable later width left the 0.4 law at 0.344 and 0.324. This extra information did not produce a consistent advantage across both years.

## Physics

A physical obstacle array does not justify assigning the same resistance law to every field section.

## Prediction

All three fixed depth exponents lost on area log error in each year when later widths were withheld.

## Decision

Reject basin-wide substitution. Require independent geometry and evidence of a shallow resistance regime first.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-obstacle-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-obstacle-20261229.json)
