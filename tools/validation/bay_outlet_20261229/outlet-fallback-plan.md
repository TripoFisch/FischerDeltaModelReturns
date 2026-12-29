# How does the ensemble compare with Sturgeon’s seven-day fallback?

Holding yesterday’s DTO value is a useful control, while the Bay runner can instead carry a seven-day mean into the extension. Which gives a better freshwater input after the first two days?

## Design

Use the exact earlier 895 simulated launch times, lag assumptions and signed forecasts. Keep January 2021, January 2023 and previous gap exclusions fixed. Verify input and solver hashes. Reproduce the earlier signed results before comparison. Supply the Bay runner only pre-cutoff daily DTO as its daily retrieval. Close off network and wind input and present a nominal 48-hour source ending at launch plus 47 hours. Call extension_hours unmodified. Intercept the precise freshwater vector at the start of the fit, before any field reconstruction or file access. No network correction or forecast vintage is synthesized.

Require every sampled hour from the start of day three through the end of day fourteen, plus the single previous joining hour, to agree with the independently calculated trailing seven-day input to 10⁻⁹ m³/s. If the unaltered runner cannot be used, preserve the failed comparison. No substitute implementation. Retain the documentation distinction between an unavailable network and the available network’s separate variation.

Compare the native weekly fallback with last eligible DTO and the already frozen ensemble, without learning any new parameters. Score daily leads three through fourteen pooled and individually and report the average discharge over that window. Include two additional delays, each year, actual non-overlapping starts and the provisional four-station proxy on exactly the complete fourteen-day windows of the original simulation. Do not use an observed target to fill the first two days.

## Evidence and decision

Require lower pooled RMS and mean absolute error against Dayflow than both controls at the central reporting lag, lower RMS on disjoint launches against both, and no calendar or delay RMS degradation above two percent against the better control. Require no more than five percent degradation on the auxiliary provisional 2024 proxy for the primary two-day delay. Count ties and wins against the runner fallback. If any comparison fails, do not select a replacement.

## Calendar and protection

Only the already archived public CDEC DTO files and DWR Dayflow accounts from calendar 2021, 2023 and January–September 2024. The four authorized public USGS gauges for the earlier sensitivity remain limited to 1 January through 16 September UTC, 2024. Use only those hashes and only as a retrospective target. No additional requests. No 2022 discharge gauge files, 2025, C97 or other protected campaigns. These familiar dates are development data. All numerical work remains on the local Proxmox research guest. No production change.

## Limits

This checks the driver vector of one fallback branch. A runner using the network can superimpose separately forecast exchange on this value. No complete forecast or network publication was evaluated. Neither daily series has archived first-release times.
