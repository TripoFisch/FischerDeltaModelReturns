# Do the once and twice daily waves need different lags?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-multiband-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Separate harmonic responses missed much of the information carried by the rest of the wave.

## Question

Small channels with off-channel storage can fractionally delay different frequencies by different amounts.

## Method

Use one- and twice-daily projections at 23.93447 h and 12.4206012 h plus an optional 6.2103006 h overtide. Fit the discrepancy using only the preceding 72 h. Estimate relative amplitude and phase using complex coefficients, with a small prior on unity equal to 1% of the total harmonic energy. Apply each response to its component in the simulated future and leave the remainder alone or use the original derivative response on the remainder. Preserve total predicted volume.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water.

## Results

Correcting two principal modes scored 156.74 and adding the overtide 155.48, compared with 117.80 for the earlier estimate. Both two- and three-mode corrections exceeded the 5% comparison threshold on 23 full runs.

Returning the slope correction on the remaining signal gave 113.51 and 113.84. That helped only 11 of 24 against the existing control. On day 14 the first hybrid scored 108.07 and worsened six cases by over 5%.

The two-mode hybrid missed only three turns but predicted 31 false turns. Its worst stressed weekly or 14-day loss was 56.19% against unadjusted water.

## Physics

A three-day fit mixes neighboring constituents. Energy left outside the projected harmonics strongly affects the result.

## Prediction

The split did not improve a typical record consistently and did not pass the timing challenge.

## Decision

Reject a replacement based on independent harmonic gains in this short history.

## Limitations

Unit is m³/s for discharge RMSE. The model's time step is five minutes and target spacing is fifteen. The stricter comparator estimates amplitude and a slope term from the preceding three days. A timestamp perturbation tests uncertainty, not an observed equipment failure. The twelve extra traces are 72 hours each, outside the six scoring windows but previously examined. Physical currents and channel volumes are unchanged.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-multiband-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-multiband-20261229.json)
