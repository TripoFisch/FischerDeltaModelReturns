# Upper Sacramento waves already in the river

December 27, 2026 UTC. Six advance plans accompany this report. Use the plans for exact scope and controls. Model 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the earlier local watershed changes. All work stayed local. No historical prediction or model default changed. A helper initially advanced the folder suffix one day. The six unaltered plans were moved alongside the evidence and their notebook paths corrected.

## How much warning did we get?

An upstream gauge sometimes sees the changing flow hours before the next gauge. Treat the measured downstream flow at issue as the reference. Translate only the upstream change since one travel time earlier. Stop evolving once the last observed change has arrived. The clock integrates 1 km sections at 1.5 times water speed using the prior 72 hours and pre-April shapes from [the operations study](../river_operations/README.md). The map geometry uses the later survey file. This comparison tests prospective inputs at river gauges. A hydraulic simulation would still have to reconcile releases, lateral inflows and storage.

During the first travel time, the following are RMS / mean absolute errors in m³/s. Each comparison uses identical hours and USGS gauges. Times are issue and lead pairs, including overlaps.

| Site | Start month | Pairs | Hold | One reach | With side streams |
| --- | --- | ---: | ---: | ---: | ---: |
| Bend Bridge | Apr | 823 | 20.17 / 9.03 | 23.83 / 10.74 | 22.84 / 9.90 |
| Bend Bridge | Nov | 1,390 | 7.98 / 3.41 | 7.87 / 3.62 | 6.50 / 2.83 |
| Colusa | Apr | 2,244 | 44.35 / 27.68 | 39.75 / 22.88 | 34.70 / 20.04 |
| Colusa | Nov | 3,496 | 23.75 / 11.60 | 19.38 / 9.13 | 17.59 / 8.46 |
| Wilkins Slough | Apr | 606 | 12.50 / 7.53 | 6.28 / 3.22 | 6.28 / 3.22 |
| Wilkins Slough | Nov | 1,012 | 7.49 / 3.36 | 2.64 / 1.36 | 2.64 / 1.36 |

Only Wilkins consistently cleared the one-reach screen. The travel time from Colusa was 8.09–9.92 hours in April and 8.84–11.18 in November. Adding farther reaches helped on average but failed at specific leads. Side streams are mouth proxies. The separate 470-minute Keswick delay was taken from the operations report and failed the two-season test. All cases had nonnegative predicted discharge.

## Boundaries of the evidence

- Use the previously open April 1 07 UTC through April 26 07 UTC exclusive and November 1 through December 3 08 UTC inclusive archives. Exclude explicit estimates and retain missing values. The first issues are April 8 07 and November 8 00 UTC. Every six hours gives 72 and 102 starts. The four fixed cases are included. The wave calculations never receive later readings. Record availability in real time remains unknown. Revisions, previously studied periods and overlapping starts limit conclusions.
- Forecast through hour 336 or the observation cutoff. In addition to all starts, 16 and 46 starts respectively have the full time span. Bend Bridge has missing readings even there in November. `rolling.json` includes paired counts, bias, absolute and RMS error, each lead interval, full-span starts, negative counts, four fixed cases and common provider hours. Each supported group needs at least 24 comparisons from four starts. Do not infer independent replication.
- Only the November 24 18 UTC issue has 15 native future hours here. The archive cannot establish the provider's maximum horizon. CNRFC was closer than any translated wave at Colusa and Wilkins. Holding was best at Bend Bridge.
- The synthetic experiment follows signed changes. Complete pulses conserve volume when integrated at shifted knots. A 300 s case began with flow already changing. The initial complete-pulse expectation failed, exposing the missing starting interval. Kept that truncated example, integrated the actual endpoints and knots separately and added a complete 300 s control. A uniform sample misses 32.8125 m³ on the truncated case. A change still flowing at the boundary is reported separately. These checks leave actual river closure untested.

## Reproduction

Use Python 3.11 or later and NumPy, with the local model packages available. From the model root run `PYTHONPATH=python python -B tools/validation/bay_arrivals_20261227/verify.py`. Keep sibling bay_clock_20261227, bay_sacramento_20261227 and river_operations evidence in place. For fresh extraction run `collect.py /srv/fdmr-compute` in a separate empty working directory on the dedicated research guest under its bounded research configuration with the original river-components-20261204 and nov19-frozen archives read-only. Verify the receipts before replacing anything. The NPZ keys are period and USGS code, with UTC seconds and discharge in m³/s. Input hashes, counts and clock checks are in arrivals.json. The provider comparison checks the original gauge times and anchors.

The first export stopped on a NumPy Boolean. Explicit Boolean conversion fixed serialization. The workstation and guest both recomputed the two complete summaries. The guest verification and 38 river, forecast, Puget and New York tests took five seconds in the research unit, peak 88,109,056 bytes. Preserve the one-reach Wilkins result for an availability and transfer check. No operational change.
