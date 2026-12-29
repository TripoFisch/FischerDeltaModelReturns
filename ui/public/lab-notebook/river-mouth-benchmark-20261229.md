# Does adding a nonlinear estimate to the stronger local response improve the forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-benchmark-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A small nonlinear addition improved all 24 nominal runs against the stronger reference, with limited transfer under timing errors.

## Question

The weaker blend improved the original model but may destroy information already present in its strongest competitor.

## Method

Compare the unmodified 72-hour correction to one quarter and one sixteenth of the difference in high-frequency signals from the nonlinear station prediction. Also replace only the residual above a six-constituent projection in the nonlinear time series, with a 25% adjustment. Preserve zero cumulative increment. Use separately lagged and stressed histories for each predictor. If a required history fails, retain the stronger existing response. Include the early 72-hour runs.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water.

## Results

Adding one sixteenth of the fast difference reduced 117.80 to 110.85. It improved 11 of 12 extra windows, giving 110.71 against 116.14. On day 14 it improved 18 of 24 with a worst loss of 4.09%.

The quarter mixture gave 104.15 but worsened five whole traces by over 5% against the stronger estimate. Retaining only the difference outside six tidal frequencies gave 105.37 with four such losses.

The small mixture missed six turns and gave 30 false turns. Its worst stressed weekly or 14-day loss against unadjusted water was 49.94%. The unchanged gap fallback did not recover any of the missing-window information.

## Physics

A small fast correction helps where the shape of the prior solution is wrong, even after a phase fit. This does not establish a change to branch momentum.

## Prediction

A lower mean does not resolve the risk of shifting an already accurate tide.

## Decision

Take the one-sixteenth option forward as a diagnostic alongside the direct shift. No live activation.

## Limitations

Unit is m³/s for discharge RMSE. The model's time step is five minutes and target spacing is fifteen. The stricter comparator estimates amplitude and a slope term from the preceding three days. A timestamp perturbation tests uncertainty, not an observed equipment failure. The twelve extra traces are 72 hours each, outside the six scoring windows but previously examined. Physical currents and channel volumes are unchanged.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-benchmark-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-benchmark-20261229.json)
