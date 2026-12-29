# Can we improve turn forecasts by giving the approach to slack greater weight?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-slack-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Giving more weight to slack water found additional opposing flows but lost peak-speed accuracy at some stations.

## Question

Does velocity error at peak flow dominate the regression enough to hurt slack timing?

## Method

Repeat the astronomical local stress estimate using a weighted fit. Weight each squared residual by 1/(u²+s²), with u the first fitted mean and s either the prior mean fit RMS residual or the prior RMS half-split. Also test fitting the unweighted astronomical design with friction calculated once again from its first prediction and the original quadrature. Use only earlier measurements to choose scales.

## Measured

Score each instrument and their equal-weight average against holding steady, the seven-frequency forecast and its agreement correction. Keep presence and direction of opposing layers, false calls, both turn directions with 90-minute misses, week and day-14 RMS velocity. Require no losses above 5%, lower mean error and final-day error, no timing, hit or false-call losses and improvement over holding at all sites for further testing. Check full rank, conditioning and exact layer reconstruction. No promotion from these periods alone.

## Results

Using the earlier mean fit error as scale found 621 opposing readings including 619 correctly oriented, with 669 false calls. Flood timing improved to 12.09 minutes and ebb scored 14.94. Overall error was 13.41 cm/s and the largest station loss versus seven harmonics was 33.6%.

The shear scale gave 622 hits with 680 false calls, but 14.19 cm/s and three losses over 5%. Recomputing the drag term once gave 13.13 cm/s, 464 hits, 491 false calls and 21.05 minutes for ebb.

## Physics

When the fitting weight increases near slack, the solution is sensitive to small timing errors and to the chosen speed scale.

## Prediction

Recovering more opposing currents cost too much at individual stations. A repeated stress estimate did not recover the timing.

## Decision

Reject both global weighting rules and the extra fit. Test whether changes at slack can be confined to that part of the cycle.

## Limitations

Neighboring samples during a long reversal are correlated and the presence count is not an independent event count.

Use exactly the 14 NOAA primary profiles of the impedance study, at their recorded UTC times. Keep 28 days of prior observations and verify on the following 14 days. The sites span US estuaries, including the Bay and the Atlantic. These periods are now development data. Do not read new observations or use observed future flow to form the design. Fit once per issue using earlier measurements only. Treat astronomy as a deterministic driver known at issue. No salinity or DSM2 claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-slack-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-slack-20261229.json)
