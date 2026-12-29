# Do measurement clocks and gauge quality support a duration test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-clocks-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Recorded times agree across our extractions, with changing differences between agency flow records.

## Question

Check whether missing hours, sensor flags, standard-time labels and repeated measurements can change which daily water conditions are observable.

## Method

Rebuild original hourly support and compare with the frozen upstream study. Retain measurement and observation stamps, hourly and event series, source units and quality codes. Compare with existing USGS overlap wherever available. Keep November-only USGS clock comparisons distinct from spring and summer scoring. Check standard and daylight assumptions and report overlapping 14-day windows explicitly.

## Measured

Record station identities, branch, clock, sensor, units, date coverage and missing or flagged counts. Reject any unsupported identity, replacement of future gaps or transfer of the low-flow objective to a different waterway. Historical simultaneous values establish neither operational arrival nor exact accuracy.

## Results

All original on-hour arrays and flags reproduced. The 2024 and 2026 FRA hourly and event series agreed at all 3,800 overlapping hours. We preserved 40 absent or invalid hours in the primary series.

At Bend, mean absolute differences against approved USGS fit days were about 5.56 m³/s in 2021 and 0.45 in 2022. Moving by an hour had little effect. In November 2024 simultaneous readings differed by 0.96 on average, versus more than 8.7 with a one-hour shift.

## Physics

Repeated reports can originate from the same instrument. The USGS comparisons check flow and timing. They do not independently certify temperature or determine historical delivery times.

## Prediction

Retain the clock sensitivity and evaluate hourly counts on complete days only.

## Decision

Preserve measured values and gaps. No timing or sensor adjustment.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-clocks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-clocks-20261229.json)
