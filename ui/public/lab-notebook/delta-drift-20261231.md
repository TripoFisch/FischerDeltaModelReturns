# Should steady salt transport be allowed to outrun local mixing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-20261231.html) · Forecast verification · 2026-12-31 · completed

The forecast anticipated persistent rises at Middle River and Victoria Canal. Releasing the local salt limit there cut day-14 errors by more than half. The same rule increased the total error at Georgiana Slough and still missed several recent forecasts.

## Question

Does persistent movement of the predicted salt level identify where the local mixing limit loses too much salt?

## Method

Compare the four fixed methods in this plan with the existing envelope, combined and damped forecasts from delta-tide-trust-20261231. That trial had already exposed unusually negative late biases at MDM and VCU when we capped drift by the square root of elapsed time. Dates and places are not blind. Use the full locked issue trajectories from that trial and a single published geometry to describe channel connections. Do not add gauge readings or use DSM2 to choose a method. No station constants. Preserve the existing 875 start and gauge records and 56,418 primary forecast pairs. Freeze the proposals before opening the verification archive.

For each station use only its already issued Sturgeon trajectory, the archive of earlier estimates and the issue's channel assignment. Use the same 25-hour smooth of issued concentrations for all stations. At each lead calculate a persistence ratio as the distance travelled from the original smoothed value divided by the sum of all absolute steps to that lead. A repeated reversal reduces the ratio. Zero total movement gives zero. Multiply by the smaller of one and elapsed hours divided by 50, requiring two tidal days to reach full weight. The first treatment releases this fraction of the restriction, moving from the envelope to the uncapped damped estimate. A second uses the same fraction to relax the limit within the combined estimate while preserving its own amplitude and weight on the original model.

For the third treatment form an independent test of spatial coherence. Use the first reachable conductivity stations on the open channel graph from delta-dispersion-20261231. Derive each location from its recorded element at the exact issue. Suppress transfers through gates and storage pools. Use only other stations of the same quantity, issue, publication, release and target series. Sum each donor's harmonic weight times the sign of its own smooth displacement. Multiply by the sign of local displacement, clip below at zero and multiply by the same 50-hour ramp. Require two donors. This uses the direction of other forecasts without importing another station's concentration. For salinity or missing network support keep the combined value exactly. A fourth alternative releases the cap on the combined estimate only in proportion to both the temporal persistence ratio and the spatial agreement, with a single ramp. This is a proxy for coherent displacement, not a measurement of velocity.

Reproduce the primary issued and reference errors at all 350 station and day pairs. Report by quantity, station and window on the earlier matched samples including exact times and separate December 24–27 three-day and December 28–29 one-day checks. For a pass require the previous safety checks against issued, DSM2 and holding on the full sample, day 14 and the later windows. Require no worsening of either median station RMSE or pooled absolute error versus the previous combined estimate in those four panels, and no increase in median error on the exact full sample. For conductivity require both Middle River and Victoria Canal to improve on the combined method on day 14, with GSS and SDC still better than issued over the full sample. The goal is a portable method worthy of new-date testing. Do not change the already sealed salt forecast.

## Measured

Median station root mean square error, pooled mean absolute error and local signed bias

Persistence and agreement by issue and receiving channel

Tests of the measurement clock and unsupported starts

## Results

The two issued models reproduced all 56,418 matched values in 350 station and day comparisons. Of 875 station starts, 790 had eligible histories. Exactly 577 had at least two other conductivity forecasts connected on the open channel graph.

The median ratio of net movement to total smoothed movement by the last target was 1.00 at both Middle River and Victoria Canal and 0.12 at Georgiana Slough. The paired Sacramento gauges also contributed strongly to one another’s direction test.

On day 14, using both signals reduced Middle River conductivity error from 46.89 to 18.28 µS/cm and Victoria Canal from 52.56 to 17.72. The issued forecasts missed by 27.60 and 41.21. DSM2 missed by 25.63 and 37.99.

On the full test the joint rule lowered the previous station median from 38.24 to 33.86 µS/cm and pooled absolute error from 144.43 to 143.60. It beat the DSM2 reference at 22 of 23 sites. Georgiana Slough lost at 9.63 against 9.32 issued and 9.33 for DSM2. No full-window or day-14 gauge was more than 10% worse than issued under this rule.

ANH still missed the three-day protection check. ANH, FAL and GLC missed the latest single-day check. The full comparison uses older launches. Disabling spatial transfer in the marsh preserved the previous result there, including a loss to holding in the latest check. None of the eight comparisons passed all requirements.

## Physics

The time shape of the predicted trend contained useful information at two stations. Nearby gauges can share one river signal, so even their agreement is weak evidence of independent sources. No salt was transferred between cells by this experiment.

## Prediction

Only the research estimate achieved 22 of 23 lower errors. Its nearest upstream sites, later launch windows and limited spatial coverage block adoption. The original scorecard remains the measure of the forecasts actually delivered.

## Decision

Keep the issued model and the separately locked prospective test unchanged. Next test whether a short monotone segment is misleading when the full issued trajectory reverses.

## Limitations

These issue windows and their errors were examined before this study. The channel map used for donor weights is a retrospective reconstruction.

The alternatives only change station predictions. The geometric weights do not incorporate measured water speed or tide reversals, and this trial cannot prove salt conservation.

## Reproduction

Recreate the motion controls, trajectories and daily comparison with the files and commands in README.md. Check all inputs against seal.json and the decision panels against checks.csv.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the issued model and the separately locked prospective test unchanged. Next test whether a short monotone segment is misleading when the full issued trajectory reverses.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-drift-20261231.json)
