# Can a tide correction improve the timing of an independent hydraulic calculation while retaining its slow transport?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-residual-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A volume-neutral estimate improved 23 of 24 hydraulic flow traces but exposed a local problem at Bacon Island.

## Question

Errors in fast phase and in total river volume have different causes. A fast correction alone cannot stand in for missing discharge.

## Method

At the four paired 2026 solver locations use the same historical hydraulic time series as meter_tides.py and no observed future values. Use a centered 25-hour rolling filter with shortened end windows on prediction only. Test the raw water, raw plus the oscillating part of the quarter nonlinear increment, replacement of 25% or all of the fast signal with the predicted tide and the reversed increment. Subtract the exact time average of each change before addition. Verify net volume is unchanged in the whole trace. Compare fast and slow RMS errors on common centered support, both weeks and sign changes. Do not insert pointwise flows in any hydraulic cell.

## Measured

Require at least 90% prior support on 21 days and 90 of the last 100, no gaps beyond 12 hours. At least 80% whole and within each scored window. Report equally weighted errors, gains, misses, sign and day 14. Require mean and median improvement, no >5% weekly or entire deterioration and check both delays, ±15 minutes and ±3% and unqualified readings. Keep event and net volume checks separate. Report harms. No promotion from repeated dates, isolated site outputs or historical forcing.

## Results

Replacing one quarter of fast motion reduced mean error from 265.82 to 211.50 m³/s and the interior fast error from 260.67 to 204.76. Slower error changed from 48.53 to 48.22. The largest fractional volume residual was below 5×10⁻¹⁷.

The nominal first week of 2 November at Bacon Island lost 5.84%. The October 18 and November 2 records there account for all 11 weekly or whole-duration losses exceeding 5% across stresses. Complete replacement raised one error by 100.79%. Just adding the nonlinear increment increased mean error to 269.23. Reversing it scored 269.37.

Absolute lag fell from 21.49 to 18.46 minutes, misses rose from 9 to 11 and false turns fell from 24 to 18. At these same sites the standalone estimate scored 232.26.

## Physics

The volume constraint covers the entire trace only. Instantaneous continuity at junctions and travel of dissolved salt are untested. A historical solution with an adjusted point estimate remains a diagnostic.

## Prediction

A large mean improvement still fails the predeclared local veto. Most gain came from the fast component rather than changing the average flow.

## Decision

Keep the hydraulic solution untouched. Test a physical phase response and bounds on the oscillation before drawing hydraulic conclusions.

## Limitations

Site starts receive equal weight. Error is root mean square signed-discharge error in m³/s at the native gauge, without smoothing the target. These are reconstructed issue-time estimates with later USGS snapshots. Actual delivery and subsequent revisions are unknown. Sensor perturbations are sensitivity scenarios. Their outcomes are correlated and must not be counted as new forecasts. Comparison is with the same released water reconstructed under historical conditions. This is a readout, with no update to any river cell or flux.

Replayed USGS continuous discharge 00060. Later revisions and delivery times unknown. No 2025 access. Prior predictions are sealed before scores. The 2022–24 and 2026 dates were used in earlier studies. June and December of 2016 and 2020 are separate tests of this rule. No common issued external reference identified. Peak times and sign are diagnostics, not ecological thresholds.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-residual-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-residual-20261229.json)
