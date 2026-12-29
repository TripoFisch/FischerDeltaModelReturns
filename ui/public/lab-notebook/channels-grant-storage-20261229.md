# Can tidal storage and throughflow at a side channel be separated before correcting a reversal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-grant-storage-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A delayed response to channel filling cut Grant Line’s flow error by 0.13 m³/s. The estimate still missed 210 of 515 measured reversals.

## Question

The gauge at the west end of Grant Line measures a balance between throughflow and filling upstream storage. Does a common phase correction distort the timing of that balance?

## Method

Use Sturgeon end discharges and the mapped projection at 11 USGS gauges on six starts. Compare existing one-sixteenth blend, raw solver and hold to the local blend plus a bounded response to the end-flow difference, a two-timescale storage response and a nonlinear flow-direction contrast. Estimate coefficients only from prior 72 hours, with a one-day cutoff stress. Preserve flow integral by removing the mean of each increment. The proposed readouts never alter network hydraulics.

## Measured

Keep 80% observed coverage and the prior 90-minute same-direction matching rule. Check Grant Line, all 11 sites, both weeks and last day. Preserve signs, gaps, missed turns, false turns and ±15 minute verification. Require improvements in Grant Line and regional error and reversal counts with no >5% weekly damage to call it a candidate. Report observation gaps and clock sensitivity.

## Results

Raw Grant Line flow had 38.420 m³/s error. The earlier blend had 31.923 and the one-hour plus six-hour storage response gave 31.791. It improved five of six starts and still helped with a day of missing reports and the two 15-minute timing shifts.

Across 11 gauges and 61 qualifying periods the raw mean was 209.820 m³/s. The blend and the delayed response gave 87.786 and 87.743. The delayed response improved 49 periods, beat the last measurement in all 61 and had no weekly losses above 5%. Both estimates missed 358 turns and added 92 false ones.

The direct end balance gave 31.829 m³/s at Grant Line. The direction-dependent response missed 202 turns there but raised error to 32.459 m³/s and caused two weekly losses above 5%. The delayed response and blend both added 20 false turns there.

## Physics

Water that enters storage can return later. The difference between the ends can also reflect withdrawals. The meter and seasonal barrier are at opposite ends of the canal.

## Prediction

The small improvement in magnitude did not improve the timing of the direction changes. There is no matched DSM2 discharge result here.

## Decision

Keep the existing estimate. Look for time-resolved intake and forebay operations before making a storage inference from the end flows.

## Limitations

Only the prediction at the meter changes. The local fit uses three previous days, and the six starts do not establish the response in a different operating season.

Historical 2026 water, 390-file public discharge collection, existing registration and delivery caveats. No use of operations after the cutoff. All dates previously seen. Changes in end discharge can also contain lateral withdrawals. This is a test of the signal available to a gauge readout, not a specific pump inference.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-grant-storage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-grant-storage-20261229.json)
