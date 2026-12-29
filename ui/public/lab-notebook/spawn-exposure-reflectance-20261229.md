# Can inconsistent satellite scale metadata displace the apparent shoreline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-reflectance-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

The advertised additive offset made almost all water-class pixels negative in one or both bands.

## Question

The initial masked green and near-infrared calculation gave negative reflectance at some stations and implausibly long distances to water. Does the catalog offset conflict with the stored pixels?

## Method

Preserve the original label-based result. Retain processing baseline and offset flags. Measure the share of scene-classified water cells with nonnegative green and near-infrared reflectance after both interpretations. Test the sign of green minus near-infrared DN for an offset-independent contrast and sensitivity to thresholds ±0.10 in the normalized unshifted DN ratio. Compare the scene water class and visual aerial reference, including uncertainty from 20 m class and nominal coordinates.

## Measured

A common additive shift cancels from the difference when scales match. Draw no bathymetric inference, issue no revised model coordinates, and do not treat the unshifted ratio as a validated physical reflectance. Preserve both contradictory descriptions, their raw hashes and observed consequences.

## Results

Only 500 of 37,275 usable water-class pixels in May and 730 of 50,073 in July remained nonnegative in both bands with the advertised scale. Processing flags differed despite the similar behavior.

Using only the sign of the band difference placed water roughly 60 and 23 m from FTA. THA remained over 230 m from that contrast. At FRA the sign, unshifted sensitivity and scene classification all pointed around 98 m away.

## Physics

A common offset cancels in a difference. The sign test still cannot distinguish every shaded bank, gravel bar or canal.

## Prediction

Neither image nor the station table is a surveyed hydraulic boundary.

## Decision

Keep both scale interpretations and the source caution. Do not snap the model to either detection.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-reflectance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-reflectance-20261229.json)
