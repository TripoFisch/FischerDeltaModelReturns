# Do older forecast errors give more honest ranges as new data arrive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-window-sequential-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Updating uncertainty from earlier errors improved the score with a concentration allowance, but its recent ranges still missed about three readings in ten.

## Question

Calibration from 2017–18 missed many recent observations. Does sequential recalibration improve the width and reliability of the intervals?

## Method

Start with only the 2017 and 2018 scores. At every later launch allow an earlier forecast into the calibration only when that entire verification period ended at least 24 hours before the new launch. Derive the timing from the archived issue, number of quarters and step. Earlier data may have been revised. Guard the current and all later labels while forming each set of quantiles.

Use the smooth return and the same fixed density tests. Compare expanding weekly and daily normalized limits, the four most recent eligible starts for each, a weekly scale using only the last seven days for the daily-mean changes, and a local concentration floor based on the previous week's mean. For the seven-day alternative cap the 25-hour block lag at two blocks and use at least four paired differences. For the floor combine the weekly scale and 10% of the mean in quadrature. Include the original frozen 2017–18 weekly and daily bands. Keep regional and Port Chicago support visible.

## Measured

Compare nominal 80% coverage, width, tail misses and interval score in µS/cm with equal weight per supported gauge-day. Include all days, days 1–5 and day 14. Compare to the prior interval study only on the exact shared outputs.

Target 75–85% coverage and lower scores than fixed weekly calibration on calendar and recent dates with no loss on day 14. Reject a method that simply widens all limits or erases unsupported dates. The original chronology has been viewed, so treat the whole test as a diagnostic.

## Results

Using a 10% concentration allowance in quadrature covered 82.68% of older readings and scored 1,058.21 compared with 81.14% and 1,396.79 for the fixed weekly scale. Recent coverage was 69.59% and score 1,699.50 compared with 68.77% and 2,074.46.

Recent coverage was 69.45% for expanding weekly calibration, 69.26% using only the latest four and 68.60% on the shorter alternative. Port Chicago reached 92.94% with the allowance. The region reached 64.84% on day 14 with 23.49% above the upper limit.

## Physics

Changing supply across seasons can change the distribution of forecast errors. The underlying model remains unchanged.

## Prediction

The concentration allowance helps the score but does not protect enough recent observations.

## Decision

Withhold the ranges and check if separating concentration groups improves the two-sided misses.

## Limitations

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

## Reproduction

Follow reproduce.md to check the public results against the evidence tables. Individual historical traces require the archived inputs. The offline replay reproduced all 48 listed evidence files byte for byte.

## Record history

- 2026-12-29 · Registered the comparison, cutoff, scope, methods and decision rule before evaluating the alternatives.
- 2026-12-29 · Withhold the ranges and check if separating concentration groups improves the two-sided misses.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-window-sequential-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-window-sequential-20261229.json)
