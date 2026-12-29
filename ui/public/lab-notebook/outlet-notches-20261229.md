# Can the Sun and Moon help us shorten the measurement delay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/outlet-notches-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A six-cycle causal filter reduced the effective lag from 36.125 to 22.01 hours and first-day RMS from 196.64 to 179.48 m³/s against the most recent low-pass control. Winter supplied most of the gain.

## Question

The fitted tidal extrapolations could not reliably beat a 36-hour-old filtered value. Can a shorter causal filter remove the same astronomical cycles while retaining more recent discharge changes?

## Method

Keep only the four historically archived USGS 2024 sites and the fixed UTC−8 day. Use approved, unqualified values except for the explicitly provisional Dutch Slough. Remove all missing, equipment or estimated observations. Launch at midnight and require five uninterrupted previous days ending strictly before the assumed publication cutoff. The primary cutoff is three hours before launch. Repeat with zero and twelve hours. Never fill past gaps. Use the original complete-day support on the clean four-station sensitivity.

Form the centered calendar-day target as one 385-point filter from the previous 24, 24, 25 and daily-average 24 hour boxes. Verify exact recovery of all earlier complete targets. A single daily target reaches from 36 hours before that day through 36 hours after its end. Separate each score into mass that is already available at the issue and that remaining unknown. Score days three to fourteen separately where there can be no such overlap. Never use the centered target before its last observation. Keep all source signs.

Repeat identical forecasts and targets before testing any new filter. Use the six earlier astronomical and shallow-water frequencies unchanged. Estimate a low-frequency endpoint at the last admissible quarter-hour and persist it across all leads, without attempting to predict the full reversing tidal signal. Compare each date at its original delay. Include the previous controls and the complete-day overlap separately.

First, build a nonnegative filter for each sinusoid. Choose the nearest two lags bracketing half a cycle and solve for the three weights, including the present, to have unit sum and zero response to both quadratures. Convolve those six filters with a trailing one-hour mean. Report resulting delay and unremoved signal at nearby frequencies.

Second, estimate a freshwater random walk in white observation noise over the full prior five days while treating all six astronomical signals as deterministic nuisance columns. Use the minimum variance unbiased linear estimator with measurement variance one and process variance per quarter hour 1/96². This assumes a one-day freshwater change around one tenth of residual quarter-hour noise. Report the signed filter and sensitivity at one-quarter and four times that process variance. These are fixed priors.

Third, test an equal-weight combination of the stale DTO and latest complete 290-point estimate. This asks if independent water accounting is useful when tidal corrections fail. No fitted magnitude, local timing or endpoint offset. Preserve the complete signed residual panel and non-overlapping subset.

## Measured

Require unity constant gain and sinusoid cancellation to 10⁻¹⁰ for each new pure measurement filter. Report residual at the sidebands, centroid lag and white-noise gain. Repeat cutoff perturbation and observation support checks.

To warrant more study, require at least 40 paired first days, at least 14 complete 14-day launches and strictly lower day-one RMS and mean absolute error than holding the complete moving average and the latest 290-point estimate. Require lower RMS across days three through fourteen on complete windows compared with the 385-point hold. Neither the winter nor summer day-one RMS may worsen by more than five percent against that control, and neither other delay may worsen by over five percent. Require no more than five percent Dayflow day-one RMS increase against the same holding control.

Use continuous magnitudes in m³/s, paired wins, losses and their average margin against the 385-point persistence control. A passing signal remains conditional on new dates, genuinely available source vintages and an independently approved Dutch Slough record.

## Results

The six filters preserved a constant and canceled the registered pure sinusoids. The main three-hour-delay panel had 66 paired first days. RMS was 213.68 m³/s for the complete daily hold, 196.64 for the shorter three-pass hold, 179.48 for the new filter and 196.18 for the equal blend of stale DTO with the three-pass estimate.

The new filter won 33 daily comparisons by an average 100.63 m³/s and lost 33 by 70.20 against the daily hold. Winter improved from 323.0 to 257.5. Summer worsened from 110.1 to 112.9, and summer error against the daily account increased from 97.0 to 122.8. The simpler blend did better during summer.

On the 19 complete fourteen-day windows, days three through fourteen improved from 440.1 to 423.6 m³/s against the daily hold. Day fourteen alone improved from 607.5 to 589.9. Only two of those windows were disjoint.

The three random-walk projections failed the first-day criterion. The equal blend also passed the registered follow-up screen, with a much smaller overall RMS benefit.

## Physics

Purposely cancelling six cycles can reduce filter delay on strongly tidal discharge. Real residuals vary with atmospheric loading, storage and the tidal spectrum.

## Prediction

Two approaches passed these simulated launch screens. The four-channel proxy depends on one provisional gauge, and summer deterioration against the revised account warrants caution.

## Decision

Keep both approaches for independent tests. Require additional seasons, release timestamps and approved input support before an operating decision.

## Limitations

A tidally filtered river discharge retains atmospheric and estuary storage effects. It is not equivalent to a daily administrative balance. A nominal reporting delay cannot reproduce unknown field outages, edits or publication timing. Forecast dates here overlap and sample incomplete months.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep both approaches for independent tests. Require additional seasons, release timestamps and approved input support before an operating decision.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/outlet-notches-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/outlet-notches-20261229.json)
