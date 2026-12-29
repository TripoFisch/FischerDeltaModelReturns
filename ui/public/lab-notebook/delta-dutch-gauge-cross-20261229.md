# Does moving the assumed observation within the cross section change the diagnosis?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-gauge-cross-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Coordinates change the errors by much less than the missing salt during the late replay.

## Question

The historic DSJ conductivity listing and mapped USGS discharge reference differ by 262 m. The model could be sampling a different side of a flow change.

## Method

Keep channel 274, issue dates and all controls fixed. Extract modeled flow at the present sample, at the projected DWR conductivity location, at the USGS gauge projection and at both channel ends. Compare their phase, mean level and flow directions against exact 15-minute discharge measurements at 11313433. Extract concentration at the same five locations without changing the initial analysis, using all six histories. Separate eligible readings, later record gaps and source independence from location. Do not treat the fields as a validated multi-bank model.

## Measured

Check whole and late errors, phase and bias. Require identical original samples and verified sign conventions. Keep independent quantities separate. This is a sensitivity test, never pick a new sample point by minimum RMSE. Do not use a station as an independent measurement of itself.

## Results

Across six starts mean conductivity RMS error is 199.80 µS/cm at the model position, 200.54 at the older DWR position and 194.36 at the discharge gauge projection. The upstream endpoint scores about 148.95 without evidence that a gauge was located there.

Moving from the model position to the USGS projection changes the mean native discharge error from 58.94 to 58.19 m³/s. The corresponding end-flow interpolation changes from 59.76 to 59.08.

## Physics

Real placement uncertainty has a measurable effect. Substituting the upstream endpoint would give a favorable score for the wrong location.

## Prediction

These are repeated samples of the same modeled water. The small gain does not validate a sensor move.

## Decision

Keep the measurement locations explicit. Use a traceable station history before changing the production operator.

## Limitations

The USGS flow projection does not establish where a conductivity probe sampled the water column.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-gauge-cross-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-gauge-cross-20261229.json)
