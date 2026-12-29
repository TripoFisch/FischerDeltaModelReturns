# Do older forecast errors give more honest ranges as new data arrive?

2026-12-29 · a175fc13f535c891673f08b5001414119d88f102

Calibration from 2017–18 missed many recent observations. Does sequential recalibration improve the width and reliability of the intervals?

Start with only the 2017 and 2018 scores. At every later launch allow an earlier forecast into the calibration only when that entire verification period ended at least 24 hours before the new launch. Derive the timing from the archived issue, number of quarters and step. Earlier data may have been revised. Guard the current and all later labels while forming each set of quantiles.

Use the smooth return and the same fixed density tests. Compare expanding weekly and daily normalized limits, the four most recent eligible starts for each, a weekly scale using only the last seven days for the daily-mean changes, and a local concentration floor based on the previous week's mean. For the seven-day alternative cap the 25-hour block lag at two blocks and use at least four paired differences. For the floor combine the weekly scale and 10% of the mean in quadrature. Include the original frozen 2017–18 weekly and daily bands. Keep regional and Port Chicago support visible.

Compare nominal 80% coverage, width, tail misses and interval score in µS/cm with equal weight per supported gauge-day. Include all days, days 1–5 and day 14. Compare to the prior interval study only on the exact shared outputs.

Target 75–85% coverage and lower scores than fixed weekly calibration on calendar and recent dates with no loss on day 14. Reject a method that simply widens all limits or erases unsupported dates. The original chronology has been viewed, so treat the whole test as a diagnostic.

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

This is a follow-up after seeing the initial experiment. Use the exact [open station inputs](../bay_tide_memory_20261229/inputs.json) and the [first results](results.txt) from this study.
