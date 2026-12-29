# Which Feather River channels supply the Gridley thermometers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-branches-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

The two Feather River sensors describe different reaches. Adding the branch flow a second time would double count water.

## Question

Does a single upstream release represent the water at FOW and Gridley, and where do the regulated and low-flow channels actually meet?

## Method

Use DWR diagrams, mapped station descriptions and archived CDEC metadata for Thermalito, Oroville, the low-flow channel, FOW and Gridley. Cross-check the Sacramento sequence and adjacent mainstem thermometers for later transfer. Query small 2021–23 CDEC samples for viable temperature and discharge sensors. Before the challenge read metadata only for newly selected gauges. Retain acquisition timestamps and source addresses.

## Measured

Record station identities, branch, clock, sensor, units, date coverage and missing or flagged counts. Reject any unsupported identity, replacement of future gaps or transfer of the low-flow objective to a different waterway. Historical simultaneous values establish neither operational arrival nor exact accuracy.

## Results

California lists FRA at mile 61.6 above the outlet, FTA below Thermalito Afterbay and THA as total regulated release. FOW lies near the southern wildlife area boundary. Gridley is farther downstream.

A 2023 pilot found 49 hourly and 193 event temperatures at FRA. Nearby FTA, FOW and Gridley had event records. No usable hourly 25 temperature appeared at the candidate lower Sacramento locations in the pilot.

## Physics

The branch can affect temperature without adding another inflow to the reported total. A single bank gauge cannot establish full lateral mixing.

## Prediction

These identities support a separate low-flow temperature trial. They do not establish accuracy.

## Decision

Use FRA as an independent transfer site and retain FTA as the existing mixed-reach observation.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-branches-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-branches-20261229.json)
