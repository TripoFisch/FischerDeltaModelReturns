# Can we anticipate net discharge before a tidal filter catches up?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/outlet-nowcast-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A fitted tide or repeated lunar day could not reliably improve tomorrow’s filtered discharge against the most recent eligible low-pass estimate.

## Question

Do recent quarter-hourly readings carry enough information to estimate tomorrow’s four-channel freshwater signal before the centered diagnostic is available?

## Method

Keep only the four historically archived USGS 2024 sites and the fixed UTC−8 day. Use approved, unqualified values except for the explicitly provisional Dutch Slough. Remove all missing, equipment or estimated observations. Launch at midnight and require five uninterrupted previous days ending strictly before the assumed publication cutoff. The primary cutoff is three hours before launch. Repeat with zero and twelve hours. Never fill past gaps. Use the original complete-day support on the clean four-station sensitivity.

Form the centered calendar-day target as one 385-point filter from the previous 24, 24, 25 and daily-average 24 hour boxes. Verify exact recovery of all earlier complete targets. A single daily target reaches from 36 hours before that day through 36 hours after its end. Separate each score into mass that is already available at the issue and that remaining unknown. Score days three to fourteen separately where there can be no such overlap. Never use the centered target before its last observation. Keep all source signs.

Primary control is holding the latest complete causal 385-point average. Also compare holding the latest available 290-point low-pass, the last raw sum of four instruments and stale DTO from three calendar days before launch. Each experimental continuation uses only the summed prior measurements. For a simple cyclic control repeat the last 99 quarter-hours. For a harmonic alternative fit the last five days with intercept, linear trend and sinusoidal pairs at 23.9345, 25.8193, 12.4206, 12, 6.2103 and the sum of lunar and solar semidiurnal frequencies. Extrapolate the tide with the trend either halted at the cutoff or damped over one day. Append predictions only in the portion of the convolution still unknown at issue. Do not select frequencies from the target.

Verify a reconstructed synthetic tide, constant input, time-window normalization, exact lead timestamps, and invariance to a change of every withheld sensor value. Report winter and summer contrasts, day one, day three, day fourteen, all available leads, a complete-window panel and non-overlapping launches. Preserve any unavailable tests and the complete-case denominator. Keep a separate auxiliary target against revised daily Dayflow on identical days.

## Measured

To warrant more study, require at least 40 paired first days, at least 14 complete 14-day launches and strictly lower day-one RMS and mean absolute error than holding the complete moving average and the latest 290-point estimate. Require lower RMS across days three through fourteen on complete windows compared with the 385-point hold. Neither the winter nor summer day-one RMS may worsen by more than five percent against that control, and neither other delay may worsen by over five percent. Require no more than five percent Dayflow day-one RMS increase against the same holding control.

Use continuous magnitudes in m³/s, paired wins, losses and their average margin against the 385-point persistence control. A passing signal remains conditional on new dates, genuinely available source vintages and an independently approved Dutch Slough record.

## Results

The reconstructed 385-point target matched the earlier four-channel daily proxy within 2.3 × 10⁻¹³ m³/s. The primary three-hour delay allowed 66 first days, 19 complete fortnight launches and only two disjoint complete windows.

At three hours, the first-day RMS was 213.68 m³/s for the last complete daily moving average and 196.64 for the most recent 290-point estimate. Repeating the previous 99 samples reached 209.66, the fitted tide 238.40 and the damped extension 255.59. Raw instantaneous persistence scored 5,718.36 because of the reversing tide.

Only 14.62% of the first-day filter's weight was available by issue, 0.093% on the second day and none thereafter. On days three through fourteen the repeated cycle scored 375.1 versus 440.1 for the daily hold, but missed the winter and summer requirement.

## Physics

A reversed instantaneous discharge is normal in a tidal reach. Repeating or fitting an entire oscillation required more precision than was achieved on these dates.

## Prediction

All extrapolation candidates failed the first-day criterion. The filtered signal and reviewed Dayflow are different targets.

## Decision

Reject these three forecasts. Test shorter causal filters that remove the known cycles directly, with the same cutoffs and denominators.

## Limitations

A tidally filtered river discharge retains atmospheric and estuary storage effects. It is not equivalent to a daily administrative balance. A nominal reporting delay cannot reproduce unknown field outages, edits or publication timing. Forecast dates here overlap and sample incomplete months.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject these three forecasts. Test shorter causal filters that remove the known cycles directly, with the same cutoffs and denominators.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/outlet-nowcast-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/outlet-nowcast-20261229.json)
