# Can we shelter a good tide estimate from a one-sample clock error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-ambiguity-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

One-sample tolerance protected against some clock offsets at the cost of genuine tidal timing.

## Question

A small apparent phase change could result entirely from ambiguity in the timestamp of a discharge sample.

## Method

Apply a soft dead band of 15 minutes to the phase rotation with full fitted gain. As alternatives shrink by the ratio of the squared phase to the phase variance plus a one-sample timing variance, and use a conservative half rotation. Retain a no-adjustment control. Test the two earlier and two later clock offsets separately. No station-specific switches.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water.

## Results

Subtracting fifteen minutes from the absolute rotation raised 117.80 to 145.51. Halving the phase scored 144.53. Phase-dependent shrinkage scored 115.44 but lost seven full windows by over 5% relative to the earlier three-day estimate.

Against unadjusted water the worst weekly or 14-day losses across timing and other checks were 7.82%, 20.27% and 21.52%. None satisfied 5%.

Removing a full sample of phase reduced early-training error to 106.72 but increased late-training error to 196.30. It also predicted 36 false turns and missed 11.

## Physics

A recorded tide can be shifted by a similar amount to the entire suspected timestamp offset. Shrinking all small apparent shifts loses information.

## Prediction

A single uncertainty rule did not separate clock and physical effects.

## Decision

Reject universal time subtraction. Seek a check based on independent spatial agreement or known timestamp convention.

## Limitations

Unit is m³/s for discharge RMSE. The model's time step is five minutes and target spacing is fifteen. The stricter comparator estimates amplitude and a slope term from the preceding three days. A timestamp perturbation tests uncertainty, not an observed equipment failure. The twelve extra traces are 72 hours each, outside the six scoring windows but previously examined. Physical currents and channel volumes are unchanged.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-ambiguity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-ambiguity-20261229.json)
