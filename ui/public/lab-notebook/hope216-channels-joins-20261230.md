# Can an empirical section meet the power law at the edge of its evidence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-joins-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Joining a fitted curve to the existing rating improved local later means but failed at other offsets and during earlier winters.

## Question

Does a local monotone correction retain the survey gain when it relinquishes every unsupported discharge and joins without a hydraulic step?

## Method

Keep the earlier Near and All samples and fitter. For each width and area, group ties at the same flow in log space, perform weighted nondecreasing regression with one vote per visit and anchor both endpoint responses on the reference law. Clamp interior monotone values to those endpoint bounds. Interpolate linearly in logarithmic flow and response, using the exact original prediction outside support. Reject the correction if endpoints cannot be ordered.

Compare the unclipped empirical fit, the original refit, an abrupt fallback only on unsupported flow, the continuously joined solution and a geometric half-change blend in log space. Inspect changes just inside and outside boundaries including width and velocity. Require finite area, positive width, equal treatment of ties, invariance under unit conversion and row order, exact reference outside, and no reversal in width or area. Keep the direct-power-law baseline for every unsupported case.

Report the mean absolute width and area errors and log velocity RMSE per visit, on the full sample and in range only. Check gains after taking out the best visit and separately holding each earlier year out. For every earlier year use only the other earlier years with their own bounds. Preserve the 2020 to 2023 samples as previously viewed field support.

## Measured

A portable candidate needs all three improvements against the reference on the near and all-offset comparisons including best-visit removal and no regression on pooled earlier omitted years. Require at least eight supporting visits spanning multiple years and five different flow values. Report all held-out support counts and quality restrictions.

## Results

On 24 later near-gauge visits the joined alternative had mean errors of 3.644 m in width and 21.397 square metres in area. The log speed root mean square error was 0.547.

Across offsets the width error rose from 3.829 to 3.954 m. Leaving out earlier observations raised near-gauge area error from 8.361 to 8.698 square metres and log speed error from 0.158 to 0.175.

A reduced correction and an abrupt change at the supported limits did not clear the combined checks.

## Physics

A continuous join limits extrapolation artifacts. It cannot make a section measured farther downstream equivalent to a survey at the gauge.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the unmodified flow law for operational geometry. Use the bounded join only as a labeled optical comparison.

## Limitations

The shape correction assumes representative cross sections and does not account for reversed flow or areas supplied from a different branch. Field follow-up after previous results is a development check. No change to the released fitter.

The same later visits informed the choice to investigate a smoother transition. The comparison is exploratory.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:06:48.468258+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-joins-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-joins-20261230.json)
