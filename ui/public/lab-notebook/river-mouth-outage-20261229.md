# Does fitting the tide directly on paired observations recover from regular telemetry gaps?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-outage-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A paired trend fit recovered useful local discharge estimates through regular three-hour outages.

## Question

Mean removal by a full 25-hour moving window fails if any short burst of readings is missed each day. Using a paired intercept and slow drift can avoid filling gaps.

## Method

Remove a constant and linear trend from the paired solver and gauge histories by projection, then fit a two-component derivative response at valid points. Separately compare omitting a linear trend and using a 25 h rolling mean with at least two thirds coverage. Require half the prior readings and at least 12 samples per quarter of the fitted interval. Test the original recurring three-hour gaps and complete histories. No interpolated observations. Reject ill-conditioned fits or a negative in-phase gain.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water.

## Results

The previous complete-window rule returned unadjusted water on all 24 outage cases and scored 265.82. Trend removal gave 117.74, a constant alone 117.80 and a partial rolling mean 120.17. All three improved all 24 under those gaps.

With complete inputs the trend and constant scored 116.09 and 116.17 compared with 117.80. Each improved 17. The trend lost one nominal case by 5.07% relative to the prior method.

The trend fit missed four turns during outages but predicted 32 false ones compared with nine and 24 for the fallback. Timing shifts still produced large harm.

## Physics

Fitting only paired valid points avoids filling outages and preserves estimates of rapid motion. This does not reconstruct missing through-flow.

## Prediction

A substantial outage improvement is real on this particular synthetic gap pattern. It failed the event and timing requirements.

## Decision

Keep the sparse fit as an outage experiment. Test irregular gaps and failure around slack separately.

## Limitations

Unit is m³/s for discharge RMSE. The model's time step is five minutes and target spacing is fifteen. The stricter comparator estimates amplitude and a slope term from the preceding three days. A timestamp perturbation tests uncertainty, not an observed equipment failure. The twelve extra traces are 72 hours each, outside the six scoring windows but previously examined. Physical currents and channel volumes are unchanged.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-outage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-outage-20261229.json)
