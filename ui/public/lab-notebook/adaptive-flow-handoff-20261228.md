# Does keeping the flow inside subdivided steps recover the missing marsh water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/adaptive-flow-handoff-20261228.html) · Delta salinity · 2026-12-28 · completed

Four divided solver steps explained all 798 flagged channel periods. Keeping their internal flows cleared every flag without changing ordinary steps.

## Question

When a whole step fails and the solver divides it, does a single blend of the two outside endpoints discard the actual water passed?

## Method

Record accepted durations and internal end flows during adaptive hydraulic steps. Compare unchanged single-step averaging to the sum of duration-weighted scheme means for channels, pool openings and lateral inputs. Leave integrated flooded-face counts and end states alone. Verify all original instantaneous hydraulics by reconstructing the previous water and matching every control hash. Match the timing of any large channel discrepancy to a subdivision. Repeat the signed 25-hour and 300-second continuity checks across 553 channels, before and after. Replay reserve-only on the two November starts and the Old River control on all four. Compare matched gauges and network tracer balance. Report any effect on skill separately.

## Measured

Retain a numerical repair locally only if subdivision explains the original error, all flagged marsh blocks clear, network flags decrease with none new, ordinary steps are identical, tracer balance is below 1 ppm, and there is no gauge-band RMS regression over 5 percent or lost overall primary win against holding. Require independent transport and solver tests including multiple unequal durations. Keep as a study patch if compatibility cannot be demonstrated. No claim of predictive gain without a separate skill trial.

## Results

Across 553 channels and four historical starts, the count above 1 ppm fell from 798 to zero in 30,968 channel periods. The original counts were 0 in September, 301 in October and 199 and 298 in November. All three flagged marsh intervals cleared.

Without a subdivision the water hashes were unchanged. With subdivisions, reconstructing the earlier handoff matched all control hashes. The worst November 19 step fell from 864 ppm to below 0.13 ppm.

The Rust library passed 143 tests and the combined Python suite passed 213. A separate native test exercised seven unequal intervals and a restore. A standalone pool exposed a zero-channel shape error during testing. That case passed after the two-column shape was preserved.

Across the eight independent river gauges, the repaired run beat holding the last reading in 16 of 32 whole periods. Port Chicago and Collinsville each won four of four. Bacon Island lost all four. Both reserve gauges lost their two November windows. These are separate control configurations. The day 14 comparison has fewer supported stations.

## Physics

The outside flow values alone lost part of the integrated water whenever the solver took shorter steps. We now weight each accepted interval by duration. This leaves the hydraulic solution and the flooded-area counters alone.

## Prediction

The largest adverse change in any supported gauge and lead band was under 0.007% in RMS. The water accounting repair does not solve the larger salt error.

## Decision

Retain the adaptive flow handoff locally in the stepped solver and transport driver. Rebuild the native extension together with the Python code. Nothing was deployed.

## Limitations

The historical divided steps used two halves. The additional tests cover unequal intervals. Archives and older bindings without inner flows still use the earlier approximation. The repair applies where the operated solver supplies the flow records.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Measurement times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_tidal_flux_20261228. The reports can be checked from the archived arrays with Python, NumPy and pytest. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Retain the adaptive flow handoff locally in the stepped solver and transport driver. Rebuild the native extension together with the Python code.
- 2026-12-28 · Added the station view for the predeclared comparisons. Fixed Rust documentation formatting and checked the rebuilt extension with warnings denied. The original trial hashes stay in the run receipts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/adaptive-flow-handoff-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/adaptive-flow-handoff-20261228.json)
