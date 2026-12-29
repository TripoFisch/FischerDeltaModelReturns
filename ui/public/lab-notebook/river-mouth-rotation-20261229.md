# Can a literal shift of the tide improve on a slope approximation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-rotation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A direct time shift reduced mean flow error from 117.80 to 105.67 against the earlier three-day correction.

## Question

Adding a coefficient times the slope changes higher harmonics more than the main tide. A lag in arrival time should instead shift the full waveform.

## Method

Keep the existing prior 72 hours and its 25-hour subtraction. Estimate the phase and gain from the two original coefficients. Test a literal signed shift on the five-minute prediction with interpolation, endpoint clamping and a zero-integral adjustment. Separately test the lag at unit gain, the gain without a lag, a reversed lag, and the original first-order correction. Compare directly with the stronger 72-hour baseline and unadjusted water. Report travel-time estimates by location.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water.

## Results

Unadjusted hydraulic flow scored 265.82. The direct shift improved on the stronger control in 19 of 24 full runs, with a worst increase of 0.17%. Day 14 improved from 116.46 to 106.69. The twelve additional three-day traces improved from 116.14 to 103.85.

The estimate sampled the earlier hydraulic wave by an average 15.5 minutes at Bacon, 24.2 at Middle River, 1.8 at Threemile and 30.7 at Rio Vista. At Rio Vista the older estimate scored 291.32 and the shift 246.59. Reversing the shift scored 360.26 across all sites.

Of 1,239 actual reversals, six were missed and 30 false ones predicted against nine and 24 with unadjusted water. A one-sample clock stress caused up to 50.17% weekly or full-duration harm against unadjusted water. All 1,080 overlapping earlier score rows reproduced. Relative volume residual stayed below 7×10⁻¹⁷.

## Physics

An actual sampled time displacement preserves the shape of higher-frequency features better than a first-order slope approximation in these comparisons. The time difference cannot by itself be assigned to physical travel.

## Prediction

The strongest direct improvement was at Rio Vista, with nearly no gain at Threemile. Timestamp and false-event targets were missed.

## Decision

Keep a literal shift as an experimental reference. Do not change the hydraulic clock.

## Limitations

Unit is m³/s for discharge RMSE. The model's time step is five minutes and target spacing is fifteen. The stricter comparator estimates amplitude and a slope term from the preceding three days. A timestamp perturbation tests uncertainty, not an observed equipment failure. The twelve extra traces are 72 hours each, outside the six scoring windows but previously examined. Physical currents and channel volumes are unchanged.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-rotation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-rotation-20261229.json)
