# Do tidal salt values reach the map in the units the region intended?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-salt-dimensions-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

Three regions treated fixed salinities as chloride. They displayed nearly fresh water even near the ocean.

## Question

Do the regional salt inputs, tidal solver and published salinity agree on units?

## Method

Trace all regional salt sources, isolate the existing conversion and verify one already published frame per active tidal network without reading later measurements.

## Measured

Input roles and units, conversion checks, published range, timing, file integrity and uncertainty in the intended concentration.

## Results

Three regions treated fixed salinities as chloride. They displayed nearly fresh water even near the ocean.

The published maxima were 0.06033 in Humboldt Bay, 0.03180 in the Bosporus and 0.00186 in the Mississippi–Atchafalaya tidal network. These came from one December 27 issue per region.

The separate Bay–Delta path, two networks without salinity and three chloride-based controls accounted for all six other regions.

## Physics

The writer correctly converted 19,374 mg/L to 35.0001. The error occurred upstream when fixed values such as 33.4 were treated as mg/L.

## Prediction

Tidal input units and present concentrations remain separate questions. This experiment did not score a forecast, fish response, held reading or competitor.

## Decision

Flag earlier tidal salinities in these three regions as unreliable. Test explicit inlet units separately.

## Limitations

The historical measurements and the regional source definitions establish the scale. They do not validate each assumed inlet value.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new network salt results.
- 2026-12-27 · Read one issue-time frame per open tidal network at 09:46 UTC. Retained identity and range only. Unit checks pending.
- 2026-12-27 · Results checked on 27 December UTC. Flag earlier tidal salinities in these three regions as unreliable. Test explicit inlet units separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-salt-dimensions-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-salt-dimensions-20261227.json)
