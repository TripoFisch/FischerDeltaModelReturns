# Can the tide improve an estimate of suspended sediment at the bridge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bridge-particles-supply-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

Tidal sediment estimates missed by 12.22 mg/L on average, compared with 12.09 for the held mean and 12.11 for the latest pair.

## Question

Does a tidal signal help forecast the two-depth sediment mean used at the sea entrance?

## Method

Test USGS 11455780 paired suspended sediment in mg/L. Use the configured two-sensor 25-hour mean as control and the last measured pair as persistence. Add M2, K1 and M4 to the held mean using an intercept and linear trend as nuisance terms over the prior seven days. The M4 term allows a resuspension pulse on both halves of the tidal cycle. Bound estimates by the training range.

## Measured

Use mean concentration for selection. Report upper and lower results separately against their own baselines to check vertical consistency. No settling or transport inference.

## Results

Tidal sediment estimates missed by 12.22 mg/L on average, compared with 12.09 for the held mean and 12.11 for the latest pair.

The lower sensor had more than twice the upper sensor’s mean absolute error.

## Physics

A rise from an initial estimate of 23.3 to an observed 35.2 mg/L dominated the error.

## Prediction

RMS improved from 15.46 to 14.99 but average absolute error and the first two days worsened.

## Decision

Reject the stand-alone tidal continuation.

## Limitations

Only one historical event, with revised observations, overlapping starts and no matched competing forecast. Availability by issue time is unverified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject the stand-alone tidal continuation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bridge-particles-supply-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bridge-particles-supply-20261227.json)
