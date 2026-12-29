# Can we prevent jumps when an earlier tidal trace loses a reading?

2026-12-29 · a175fc13f535c891673f08b5001414119d88f102

Where a repeated tide dropped out, the combined estimate changed by as much as 2,276 µS/cm from the correction alone. Can the earlier trace improve timing without an artificial salt pulse?

Use the earlier observed echo and timing combination, changing only the contribution of the earlier tide. Its instantaneous contribution is zero when the echoed center or the 97-point mean is missing. Compare a symmetric, two-hour raised cosine taper around each gap, the same taper over six hours, and a triangular three-hour smoother of the correction alone with zeros outside support. Test a separate 25-hour Fourier projection in moving blocks using once- and twice-daily sine and cosine components of the historical difference, fitted without any later verifying data.

Calculate the peak quarter-hour change of the extra correction at transitions into or out of support, its overall peak, and the magnitude on the clocks of individual stations. Include true outages and a synthetic loss of one hour every 25 hours in the earlier trace. Preserve original forecasting and scoring masks. Compare the mean, earlier joint, agreement-only and timing-only controls. Inspect days 1–5 and full horizon on original clocks, days 1–5 and seven days on shifted clocks. Include the conditional 50% hydraulic mix and matched QUAL on the original dates.

Use the prior dense eligibility and its weekly fallback, preserving measurement gaps. Compare against holding, the direct weekly tide and the fixed 25-hour smooth return to that tide after day five. Require at least 80% of measured quarters per band. Keep Port Chicago separate and count any loss over 5%. For each station and start compute RMS in µS/cm on identical measured clocks. Give station starts equal weight. Show days 1–5, week two, day 14 and total separately.

Require lower maximum gap-edge and total change, no 5% excess in group mean RMS on either of the two later groups and a better regional average than the original smooth method on both clocks. Compare first-five-day and full outcomes separately. No deployment claim. Interpolation is permitted only inside pre-launch historical support and may attenuate real sharp features.

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

This is a follow-up after seeing the initial experiment. Use the exact [open station inputs](../bay_tide_memory_20261229/inputs.json) and the [first results](results.txt) from this study.
