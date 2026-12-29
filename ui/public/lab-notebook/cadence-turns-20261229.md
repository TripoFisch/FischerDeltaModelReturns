# Does taking fewer readings hide enough opposing flow to explain the apparent differences between instruments?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-turns-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The simulated quarter-hour instrument missed about one in four episodes of opposing flow. That alone did not consistently reverse which forecast found more of them.

## Question

The six-minute observations supported the shear memory estimate while the fifteen-minute record gave up some detections. Is that comparison confounded by sampling cadence?

## Method

Use the complete six-minute NOAA target observations at Roe Island, Carquinez, Middle Point and the Hudson entrance. Keep the two fixed predictions from the earlier comparison, the seven-frequency estimate and the hour of shear memory. Thin only the verification observations and corresponding predictions to intervals of 12, 18 and 30 minutes at every phase. Add an alternating two-then-three-sample interval with mean 15 minutes at all five shifts, preserving the original timestamps. Count genuinely opposite measurements at 2 cm/s and contiguous events, those missed entirely, and total true and false samples per supported hour. Keep the original 90-minute matching and timing penalties at the actual clocks. Use the regular-interval matcher only for regular cadences.

## Measured

Reproduce the original six-minute scores. Report mean and worst phase by site, support and opposite events missed by duration. Distinguish loss of measured events from a changed estimator. Require a change of sign in the comparison on common observations for sampling to explain a reversed preference. Do not pool correlated phases as independent.

## Results

At six minutes there were 163 runs of opposing motion. The alternating 12 and 18 minute schedule missed between 33 and 47, averaging 39.6. Of those missed, 32.4 on average lasted just one sample and 7.2 lasted two through four. All 37 runs of at least five samples remained visible.

Even at a steady half hour every longer event was sampled, but on average 77.6 of all 163 events went unobserved. The five quarter-hour phases gave the memory forecast more detections than the tidal fit four times and fewer once. Its false counts were lower all five times.

With all readings, memory found 273 opposed samples and gave 320 false alarms. The seven-frequency fit found 263 and raised 357 false alarms. Both reproduced the earlier controls.

## Physics

Isolated changes near a reversal are easy to lose. Instrument orientation, noise and actual vertical structure can all contribute to a short event.

## Prediction

The sign of a small advantage changed at one phase. Sampling frequency alone is insufficient to explain the other archive.

## Decision

Keep short episodes visible in diagnostics. Preserve tests at the native instrument cadence.

## Limitations

Averaging equally weighted phases necessarily reproduces the original fractions. A 15-minute average here refers to spacing between samples, with no simulated instrument integration.

Use only the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All four target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-turns-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-turns-20261229.json)
