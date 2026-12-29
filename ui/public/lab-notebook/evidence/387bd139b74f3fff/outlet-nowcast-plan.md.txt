# Can we anticipate net discharge before a tidal filter catches up?

Do recent quarter-hourly readings carry enough information to estimate tomorrow’s four-channel freshwater signal before the centered diagnostic is available?

## Design

Keep only the four historically archived USGS 2024 sites and the fixed UTC−8 day. Use approved, unqualified values except for the explicitly provisional Dutch Slough. Remove all missing, equipment or estimated observations. Launch at midnight and require five uninterrupted previous days ending strictly before the assumed publication cutoff. The primary cutoff is three hours before launch. Repeat with zero and twelve hours. Never fill past gaps. Use the original complete-day support on the clean four-station sensitivity.

Form the centered calendar-day target as one 385-point filter from the previous 24, 24, 25 and daily-average 24 hour boxes. Verify exact recovery of all earlier complete targets. A single daily target reaches from 36 hours before that day through 36 hours after its end. Separate each score into mass that is already available at the issue and that remaining unknown. Score days three to fourteen separately where there can be no such overlap. Never use the centered target before its last observation. Keep all source signs.

Primary control is holding the latest complete causal 385-point average. Also compare holding the latest available 290-point low-pass, the last raw sum of four instruments and stale DTO from three calendar days before launch. Each experimental continuation uses only the summed prior measurements. For a simple cyclic control repeat the last 99 quarter-hours. For a harmonic alternative fit the last five days with intercept, linear trend and sinusoidal pairs at 23.9345, 25.8193, 12.4206, 12, 6.2103 and the sum of lunar and solar semidiurnal frequencies. Extrapolate the tide with the trend either halted at the cutoff or damped over one day. Append predictions only in the portion of the convolution still unknown at issue. Do not select frequencies from the target.

Verify a reconstructed synthetic tide, constant input, time-window normalization, exact lead timestamps, and invariance to a change of every withheld sensor value. Report winter and summer contrasts, day one, day three, day fourteen, all available leads, a complete-window panel and non-overlapping launches. Preserve any unavailable tests and the complete-case denominator. Keep a separate auxiliary target against revised daily Dayflow on identical days.

## Evidence and decision

To warrant more study, require at least 40 paired first days, at least 14 complete 14-day launches and strictly lower day-one RMS and mean absolute error than holding the complete moving average and the latest 290-point estimate. Require lower RMS across days three through fourteen on complete windows compared with the 385-point hold. Neither the winter nor summer day-one RMS may worsen by more than five percent against that control, and neither other delay may worsen by over five percent. Require no more than five percent Dayflow day-one RMS increase against the same holding control.

Use continuous magnitudes in m³/s, paired wins, losses and their average margin against the 385-point persistence control. A passing signal remains conditional on new dates, genuinely available source vintages and an independently approved Dutch Slough record.

## Calendar and protection

Only the already archived public CDEC DTO files and DWR Dayflow accounts from calendar 2021, 2023 and January–September 2024. The four authorized public USGS gauges for the earlier sensitivity remain limited to 1 January through 16 September UTC, 2024. Use only those hashes and only as a retrospective target. No additional requests. No 2022 discharge gauge files, 2025, C97 or other protected campaigns. These familiar dates are development data. All numerical work remains on the local Proxmox research guest. No production change.

## Limits

A tidally filtered river discharge retains atmospheric and estuary storage effects. It is not equivalent to a daily administrative balance. A nominal reporting delay cannot reproduce unknown field outages, edits or publication timing. Forecast dates here overlap and sample incomplete months.
