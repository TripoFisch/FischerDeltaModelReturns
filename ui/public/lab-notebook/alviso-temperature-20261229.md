# Can a local tide and heating cycle beat holding water temperature for two weeks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-temperature-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The local heating and tidal cycle reduced two-week near-bed temperature error from 1.645°C holding last and 1.046°C using yesterday’s mean to 0.848°C across four reserved cases.

## Question

How much of the near-bed temperature error at Alviso can be reduced with information from before the launch?

## Method

Use a 14 day lookback at each station and issue 14 full days starting 00 UTC on July 15 and 29 in 2016 and 2017. A window is 1,344 nominal 15-minute bins in a half-open interval. Match predictions and observations using the registered 90 second clock rule. Use strictly earlier measurements, no gap filling. Exclude a stale launch when the last valid value is more than an hour old. Exclude training or evaluation support below 80%. For 2016 the feeder has no adequate lookback. Keep those gaps visible. Reserve 2017 both stations for the frozen transfer.

Controls are the final reading, the prior day mean and the 14 day mean. Compare local solar cycles of 24 and 12 hours, tidal cycles of 12.420601 and 25.81934 hours, and the combined harmonic fit. Fit over the preceding 14 days by least squares with an intercept. Predict a stationary cycle, a 48 hour relaxation of the final day mean residual, and a variant with linear decay to the 14 day mean at day 14. Restrict all fits to the launch record. These are local time-series candidates, not predictions of the regional hydraulic solver.

Track mean absolute and root mean squared error, signed bias, daily errors, errors by days 1–3, 4–7 and 8–14, and hottest-period error. Include a 24°C degree-hour measure on matched readings as a descriptive exposure statistic, never a species-specific threshold. Repeat with exact seconds, inclusive quality flags, removing flagged spikes, shifted clocks and stale input. Keep the same evaluation mask within each comparison. No credit for a model on unsupported dates.

## Measured

Select the lowest combined 2016 main-channel RMSE among models beating the last reading and previous day mean on both issues. Do not select on held-out temperatures. Require ≥5% lower pooled 2017 RMSE versus holding the last reading and the prior day mean, improvement at both stations, stability under alternative clocks and quality masks and no deterioration above 0.10°C on a complete issue. Report all alternatives. Keep as research only pending genuine observed launch histories.

## Results

Development chose the combined solar and tidal fit with a 48 hour relaxation of the final-day offset. Its error was 0.818°C over the two 2016 main-slough launches. Incomplete 2016 feeder history disqualified both feeder launches.

On the later 2017 readings it beat both controls on both dates at both stations. Slough RMSE was 0.823°C and feeder RMSE was 0.873°C. Every registered clock and flag check retained the comparison. Week two pooled error was 0.840°C versus 1.891°C holding last.

The sum of absolute degree-hour errors above a descriptive 24°C fell from 365.5 using yesterday’s mean to 258.5. Holding a warm starting value did better on the hottest observations alone but substantially overpredicted cumulative warm exposure.

## Physics

The fitted periods are consistent with recurring daily and tidal influence on a local near-bed thermometer. They cannot identify heat flux or flow direction.

## Prediction

This cleared the local screen for two 2017 summer start dates. The two nearby gauges share conditions. Earlier observations may have been revised after the simulated launch.

## Decision

Retain as a station forecast candidate in research and test another season before any integration with Sturgeon. No issued model comparison is established.

## Limitations

Archived values can be revised. A 15-minute timestamp gives no publication guarantee. The meter is a point near the bed with possible fouling. No fish stress, gate state, cross-section or issued forecast is identified.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain as a station forecast candidate in research and test another season before any integration with Sturgeon. No issued model comparison is established.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-temperature-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-temperature-20261229.json)
