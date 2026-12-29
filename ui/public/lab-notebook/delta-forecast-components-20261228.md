# Can a forecast keep the tidal signal while trusting the last measured salinity?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-forecast-components-20261228.html) · Delta salinity · 2026-12-28 · completed

A shared correction beat the last reading more often but introduced severe new misses.

## Question

A point reading represents both a tidal phase and the background water mass. Can past measured changes tell us how much to keep of each predicted change?

## Method

For reporting at input sites only, separate each modeled change from the archived issue hold into mean and residual of consecutive 25-hour forecast blocks. Try the mean change only, the residual only and the entire change. Separately estimate one shared fraction on each component from all earlier, completely elapsed starts, or a single fraction on both. Estimate least squares against observed changes with equal station-start weight normalized by predicted energy and coefficients clipped to zero through one. Use no target masks in forming forecast blocks. Leave the first date unchanged on learned runs. Leave withheld sites and missing anchors unchanged.

## Measured

Compare all seven intervals and five and fourteen day QUAL. Treat these as point predictions only. Reject any site loss over 5%, lost hold or QUAL wins, higher matched mean or higher mean or median paired relative error over whole or week two. Require more than 96 wins over holding and positive improvement beyond the first date. Never change the mass field. No use outside the lab.

## Results

Applying a single gain estimated on completed starts raised wins from 96 to 134 out of 231 and cut mean relative error 3.62%. Separate level and swing gains won 133 with a 3.44% reduction.

At Doughty Cut on November 2 full-period error grew by 296% and 306%. Keeping only the mean or only the swings raised average error 3.60% and 3.69%. The swing calculation even produced negative values before display clipping.

## Physics

A common slope assumes similar response at very different gauges. All eight excluded time series remained identical.

## Prediction

Neither broader win counts nor smaller mean errors compensate for these severe local losses.

## Decision

Reject every point adjustment. Retain the identity calculation as a check.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject every point adjustment. Retain the identity calculation as a check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-forecast-components-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-forecast-components-20261228.json)
