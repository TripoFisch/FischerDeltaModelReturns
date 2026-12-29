# Can local changes in daily salt level warn of unreliable forecasts?

2026-12-29 · a175fc13f535c891673f08b5001414119d88f102

Can the station's changes across successive tidal days predict how uncertain the salt level becomes by day fourteen?

For each lead day compare the spread of earlier complete 25-hour block means separated by that many blocks. Require at least four valid differences, then combine their RMS in quadrature with the previous week's standard deviation. Use a floor of the larger of 5 µS/cm and 3% of the earlier weekly mean. Compare the earlier weekly scale, a square-root concentration scale, and partial pooling of the local limits across sites.

For the smooth return and for holding, learn the 10th and 90th percentiles from the four 2017–18 development dates separately for each day and method. Give each eligible station-day equal weight. Publish interval scores and coverage for the other dates without altering the limits. Report whether one tail dominates. Measure days with at least 80% observations.

Use the prior dense eligibility and its weekly fallback, preserving measurement gaps. Compare against holding, the direct weekly tide and the fixed 25-hour smooth return to that tide after day five. Require at least 80% of measured quarters per band. Keep Port Chicago separate and count any loss over 5%. For each station and start compute RMS in µS/cm on identical measured clocks. Give station starts equal weight. Show days 1–5, week two, day 14 and total separately.

The score is width plus ten times the distance to the closer limit for misses. Target 75–85% coverage, nominal 80%, on each later group and lower mean interval score than the weekly scale, with no worse day-14 score. Do not use station holdouts to adjust estimates.

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

Use the exact [input receipts](../bay_tide_memory_20261229/inputs.json) and [launch hashes](../bay_tide_memory_20261229/archive.json) of the earlier study.
