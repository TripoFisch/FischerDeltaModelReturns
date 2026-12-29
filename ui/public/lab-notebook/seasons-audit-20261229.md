# Do thermometer support, clocks and missing data change the decision?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-audit-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

Hiding all future water readings changed none of the 1,240 original predicted traces.

## Question

Are these paired results reproducible without future measurements and robust to isolated bad readings, publication delay and exposure support?

## Method

Repeat the primary predictors with all future water readings hidden at both stations. Verify every finite expected launch trajectory to absolute tolerance 0.000001°C while excluding any target-dependent clock diagnostics. For every score require the analytic identity RMSE squared equals bias squared plus centered error variance. Keep compact predictions and matching observations in the private reproducibility archive. Publish only the numerical summaries, hashes, limits and methods.

Use the old support sensitivities. Compare approved readings with exact time, expanded offsets below half a bin, all unqualified and flagged releases under the original broad rule, and the primary rule after excluding isolated spikes flanked by close readings. Derive an empirical isolated noise scale from the prelaunch record and the observed reporting increment. Flag a spike only beyond six scales with its neighbors within two scales of one another. Neither the issue nor the preceding observation can be flagged using data across launch.

Move query times 15 minutes earlier and later to test phase. Also treat the last 45 minutes of readings as unavailable and retain the preceding one-hour recency requirement. Require the same support gate. Compare paired differences under matched-member and available-case clocks separately. Within each calendar compute daily contribution and leave one weather issue out of the pooled improvement. No confidence intervals treating 15-minute readings as independent trials.

## Measured

A predictor that changes when future temperature values are hidden, or fails the common-mask arithmetic or symmetry checks, is invalid. A narrow gain that reverses under reasonable clock, quality, weather or launch exclusions remains limited. Do not treat an absent spike as proof the instrument was accurate.

## Results

All 40 joint cases were eligible and all 80 site windows were retained. The primary pooled advantage of a week of memory over 48 hours was 0.152°C. Changing the queried phase or withholding a further 45 minutes of readings left that advantage at 0.151–0.153°C.

Omitting a launch at a time reduced the smallest advantage to 0.017°C. The eight site forecasts share only four calendar dates.

After supplementing weather, 1,440 traces had zero change with targets hidden. A second arithmetic check reproduced the pooled errors, daily decomposition and degree-hour sums.

## Physics

Matching clocks and clean quality flags cannot establish sensor calibration accuracy.

## Prediction

The masking and scoring checks pass. Individual losses remain visible and the few weather events limit confidence.

## Decision

Keep the sensitivities alongside the full ledgers. No confidence claim from the total count of quarter hours.

## Limitations

Scatter inferred from adjacent readings is not a calibration certificate. Changes in actual water, turbulence or sensor placement can appear as measurement noise. A short data record cannot bound seasonal skill or evaluate long-term habitat exposure.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the sensitivities alongside the full ledgers. No confidence claim from the total count of quarter hours.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-audit-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-audit-20261229.json)
