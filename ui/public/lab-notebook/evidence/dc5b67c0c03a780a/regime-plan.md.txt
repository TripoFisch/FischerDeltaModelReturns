# Which salt observations need the widest error ranges?

2026-12-29 · a175fc13f535c891673f08b5001414119d88f102

Recent Port Chicago forecasts covered almost every measurement while the region missed too many. Does judging uncertainty against stations with comparable tidal behavior help?

Use the elapsed-date calibration rule of the sequential experiment, preserving the 24-hour reporting buffer and score masks. Reuse the weekly scale with the 10% concentration allowance. Group station starts by their prelaunch variability relative to the weekly mean. Use the median of eligible calibration samples to divide them. Independently split by earlier weekly mean conductivity and test the four combinations of these two splits. Compare an average of the four-group and all-station limits with a separate option using salinity-relative residuals through the log ratio of measurement to forecast. Flag any cut where a group has fewer than ten supported station starts and fall back to pooled limits.

Retain only nonnegative lower endpoints for the new station intervals. Include direct clipping of the earlier sequential concentration limits as a control. Disclose variation by high and low initial concentration and Port Chicago separately. Show signed misses so that a wider interval cannot masquerade as better physical transport.

Use the same 80% daily reading threshold, 10th and 90th percentiles and interval score as the earlier interval test. Include days 1–5, all days and day 14. Show only aggregate case and group errors with auditable recomputation and count every under-supported group.

Target 75–85% coverage in both groups, and lower mean interval score than the concentration method overall and at day 14. Do not declare calibrated uncertainty if performance collapses in either half of the sample.

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

This is a follow-up after seeing the initial experiment. Use the exact [open station inputs](../bay_tide_memory_20261229/inputs.json) and the [first results](results.txt) from this study.
