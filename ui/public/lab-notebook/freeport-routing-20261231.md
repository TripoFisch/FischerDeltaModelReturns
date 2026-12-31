# How far does an error in the Sacramento supply travel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-routing-20261231.html) · Forecast scoring · 2026-12-31 · completed

Replacing the Sacramento input with the prior 25-hour mean reduced pooled later flow error at all ten gauges. The largest benefit came from one bad November replay. Seven water-level errors rose and Freeport's advantage reversed when that launch was removed.

## Question

If only the incoming Sacramento rate changes, does the full network show less error at Freeport and farther downstream?

## Method

Repeat the full Sturgeon solution for six original controls and eighteen substitutions. Use only the prior source setting, its last complete 25-hour average or a repeat of that cycle. Mask future settings when testing the decision logic. Keep all other prescribed inputs and the gate schedule fixed.

Verify matching states through the issue, unchanged projections, positive water volumes, rate and control-volume accounting at node 330, Freeport and both downstream cuts. Keep the relative failure and separate absolute test at the closed upstream tip.

Compare all ten stations on their established measured clocks. Preserve the earlier and later groups, both weeks, the location sensitivities and later start omissions. Compare the no-delay screen with the actual hydraulic solution.

## Measured

Station RMS flow error, stage error after removing the period mean, strong direction errors, timing, control-volume checks and the difference between immediate and routed changes.

## Results

All 24 runs passed the active hydraulic controls. The two earlier Freeport starts had pooled RMS flow error of 10.65 m³/s. Holding the starting rate raised this to 50.62, the average gave 52.41 and the repeated cycle gave 52.48.

The original later Freeport result was 120.37 m³/s versus DSM2 at 120.42 on the same forcing. The three Sturgeon substitutions gave 95.24, 94.04 and 94.96 respectively. These changed the inputs and do not establish a head-to-head win.

On supported later starts at the Bureau slough positions and fixed locations elsewhere, the average and repeated cycle improved ten of ten pooled flow errors. Holding the last rate improved nine. The smallest gains were below 0.02 m³/s. Centered stage worsened at seven, seven and six gauges respectively.

In the November 19 second week, the average reduced Freeport RMS error from 304.55 to 74.78 m³/s, Sutter from 64.89 to 39.08, Steamboat from 68.41 to 28.61 and the Sacramento above the Delta Cross Channel from 170.26 to 56.22. That average also raised Freeport's first-week error from 60.89 to 137.67. Its second-week routed series differed from adding the same upstream change immediately by 52.47 m³/s RMS.

Excluding November 19 from the later group, using the prior mean increased Freeport error from 56.58 to 88.62 m³/s. Above the Delta Cross Channel it rose from 42.39 to 61.78 and at Steamboat from 24.14 to 32.23. Sutter still improved from 46.41 to 44.39.

## Physics

The bias travels through the network. Altering the incoming water changes slough flows, tide and storage. A direct correction at a gauge can miss the timing of those changes even if it suggests similar average skill.

## Prediction

A stationary supply avoids part of one severe overprediction but misses changing conditions elsewhere. Later pooled gains conceal earlier losses, a first-week regression and higher water-level errors.

## Decision

Reject all three blanket substitutes. Keep the original source and evaluate the onset and duration of the upstream overprediction separately.

## Limitations

The inherited boundary conditions are reconstructed. Even past settings may include smoothing informed by later inputs. This is a conditional development test, not a comparison of issued forecasts.

Supported dates vary by station. Other prescribed rates stay the same, but water-dependent controls may respond to the changed state. The result tests supply sensitivity rather than a calibrated runoff or river model.

## Reproduction

Use route_replay.py, route_grade.py and route_verify.py with the controls in reproduction.md. Preserve all 24 numerical records.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject all three blanket substitutes. Keep the original source and evaluate the onset and duration of the upstream overprediction separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-routing-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-routing-20261231.json)
