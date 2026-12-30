# Can earlier water inputs support a different season of Delta riverbed heat tests?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-early-water-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

All 13 public hydraulic feeds returned some data on a second pass. None of eight monthly windows had complete coverage. An earlier archived model state is still missing. No seasonal heat run was scored.

## Question

Can we reconstruct a full seven days of spin-up and 14 days of independent warm-season hydrology before July 22, 2026 without opening protected periods?

## Method

Check the fifteenth of each month from December 2025 to July 2026 at 08 UTC. Include a seven-day warm-up and 14 days of simulation. Match original reporting times for 12 hydraulic inputs and one gate-flow series, plus an earlier 25-hour Freeport window.

Inspect the California historical release descriptions, source requirements and previously known start dates. Repeat the same CDEC calls after the first pass returned unexpectedly empty arrays. Use the second snapshot separately and keep both replies for the evidence.

## Measured

Count available and missing readings by station, published interval and status. Check whether time series and starting states can support the native Sturgeon solver. Use no guessed flows, future starting states or repeated calendar years.

## Results

The two known local development runs start July 22 and August 3, 2026. Even a July 15 issue needs a state before July 8. The April DWR release documents a historical study ending in 2024. June describes geometry changes without documenting a new end date. July removes historical data from its main time series file.

Eight to ten of 13 feeds have a complete set of native reporting times in each window. June 15 has eight. Missing quarter-hours total 498 at Cosumnes, 88 at Yolo Bypass, 85 at Lisbon and 140 at Martinez. The longest missing Martinez sequence spans 44 quarter-hours.

Fifty-three of 94 California requests returned an empty array followed minutes later by real observations at the identical public URL. The other 41 responses were unchanged. The single-station controls also recovered. This led to a separate experiment on handling empty replies.

NOAA Martinez has every six-minute tick from June 8 to June 29. Only 1,009 align exactly with 2,017 quarter-hours. Reclamation recorded four Delta Cross Channel actions in the same interval. Neither source was substituted.

## Physics

The native solver needs earlier channel, gate, outlet and storage conditions. A set of public flow series cannot initialize those on its own.

## Prediction

No earlier seasonal test met the input requirements. The temperature comparison remains untested for these dates.

## Decision

Keep the seasonal test open. Recover an independently dated state and operations, then check a datum-aware tide reconstruction and short gaps on independent overlap. No operational solver change.

## Limitations

The public archive directory requests received HTTP 403. Metadata establishes the release descriptions but does not verify June's full contents. No large ZIPs were downloaded.

Historical gauge data may be revised or provisional. Complete times alone cannot establish exact boundary values, gate schedules, earlier water storage or issue-time availability. No heat observations or protected periods were examined.

## Reproduction

See README.md for release links and the monthly table. Run check_inventory.py offline. Recompute coverage.json with inventory.py using the original responses listed in receipts.json. A fresh fetch may differ after agency updates.

## Record history

- 2026-12-30 · Registered before opening additional archive metadata or public time series for the earlier seasonal test.
- 2026-12-30 · Completed all eight monthly coverage checks and the second pass. Preserved missing-support evidence and registered a separate CDEC retry experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-early-water-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-early-water-20261230.json)
