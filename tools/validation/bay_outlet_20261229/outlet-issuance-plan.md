# Can a deliberately stale daily flow estimate still beat holding steady?

Can learning the shape of earlier rises and recessions from prior public outflow estimates help anticipate the next fourteen daily balances, even with uncertain reporting delays?

## Design

Stage an issue every day at midnight fixed Pacific standard time, with leads 1–14 denoting the new day and the following thirteen calendar days. Require all fourteen target dates inside the same study year and at least 28 days of complete input before the oldest assumed cutoff. Use the same dates for every candidate. Use only archived DTO at the forecast step. Exclude the day in progress, plus two extra days in the principal panel. Repeat allowing no extra delay and seven extra days. Compare the last eligible DTO to a trailing three-day median and a five-day median pairwise slope damped over a two-day exponential time scale. Include the forecast evolution over the assumed additional delay.

High-risk test. Predict using up to nine similar complete historical hydrographs from the already observed DTO record. Describe the last fortnight by its signed level and scaled shape. Use absolute median magnitude at least 1 m³/s as scale, squared difference of normalized fortnightly paths plus squared relative scale difference, then the median normalized future departure from the last value across the nine closest cases. Multiply by the issue scale and add the last issue value. Use no later DTO and no dated target, station identity, review or calendar fit. No analogue may extend into the issue’s most recent fortnight. If fewer than nine are available, retain the holding forecast and count it. Keep signed estimates including negative ones.

Make revised daily Dayflow the principal target. Compare on the same days to DTO itself as an auxiliary series. Show the separately qualified four-station discharge sensitivity on complete fourteen-day windows only, clean and fixed-clock. The latter is a centered filter and shares data for adjacent days. Never use it as a predictor. Each target has its own denominator. Reject incomplete days, gaps or unauthorized sources instead of inferring values. Record the initial fallback periods and the actual last admissible reading. Perturb every future DTO on selected launches and check prediction identity before reporting.

## Evidence and decision

Record bias, mean absolute error, RMS, absolute-error wins, ties and losses, win and loss margins and sign changes on matched dates by lead and year. Report 14-day-average discharge errors, non-overlapping issue checks and a 28-day block resampling interval for paired squared-error changes. Block sampling is a dependence diagnostic only.

To warrant another experiment require lower Dayflow RMS and mean absolute error across all targets of the two-day lag run, lower Dayflow RMS on disjoint launches, no annual Dayflow RMS increase above two percent, no more than five percent RMS increase on either other reporting delay or on matched four-station windows when at least 28 launches exist. Include the day-fourteen score regardless. Do not promote any forecast without genuine release times and new forecast cases.

## Calendar and protection

Only the already archived public CDEC DTO files and DWR Dayflow accounts from calendar 2021, 2023 and January–September 2024. The four authorized public USGS gauges for the earlier sensitivity remain limited to 1 January through 16 September UTC, 2024. Use only those hashes and only as a retrospective target. No additional requests. No 2022 discharge gauge files, 2025, C97 or other protected campaigns. These familiar dates are development data. All numerical work remains on the local Proxmox research guest. No production change.

## Limits

The public archive has no issuance history. A past observation can have been revised later. These are retrospective simulated launches. A reviewed freshwater balance and filtered tidal discharge answer different questions. This analysis tests one boundary input, not the complete salinity, tide or biological forecast.
