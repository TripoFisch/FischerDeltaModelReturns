# Which salt observations need the widest error ranges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-window-regime-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Splitting the ranges by earlier concentration brought regional coverage up to 71%. Port Chicago reached 94%. Neither was close enough to the intended 80%.

## Question

Recent Port Chicago forecasts covered almost every measurement while the region missed too many. Does judging uncertainty against stations with comparable tidal behavior help?

## Method

Use the elapsed-date calibration rule of the sequential experiment, preserving the 24-hour reporting buffer and score masks. Reuse the weekly scale with the 10% concentration allowance. Group station starts by their prelaunch variability relative to the weekly mean. Use the median of eligible calibration samples to divide them. Independently split by earlier weekly mean conductivity and test the four combinations of these two splits. Compare an average of the four-group and all-station limits with a separate option using salinity-relative residuals through the log ratio of measurement to forecast. Flag any cut where a group has fewer than ten supported station starts and fall back to pooled limits.

Retain only nonnegative lower endpoints for the new station intervals. Include direct clipping of the earlier sequential concentration limits as a control. Disclose variation by high and low initial concentration and Port Chicago separately. Show signed misses so that a wider interval cannot masquerade as better physical transport.

## Measured

Use the same 80% daily reading threshold, 10th and 90th percentiles and interval score as the earlier interval test. Include days 1–5, all days and day 14. Show only aggregate case and group errors with auditable recomputation and count every under-supported group.

Target 75–85% coverage in both groups, and lower mean interval score than the concentration method overall and at day 14. Do not declare calibrated uncertainty if performance collapses in either half of the sample.

## Results

The concentration split scored 1,030.93 and covered 81.88% on older dates. The recent score was 1,711.53 with 71.06% coverage, compared with 1,692.11 and 69.59% for the nonnegative control. No sparse-group fallback was needed.

Recent day 14 coverage reached only 66.47%, with 24.42% above the upper edge. The logarithmic alternative brought Port Chicago to 76.03% but scored 1,827.93 regionally at 69.90% coverage.

## Physics

The most recent conductivity level only partly represents the upstream supply and local mixing regime. The underlying model remains unchanged.

## Prediction

Recent ranges remain too narrow even with the concentration split.

## Decision

Withhold the ranges. Supply changes and differences between sites need an independent test.

## Limitations

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

## Reproduction

Follow reproduce.md to check the public results against the evidence tables. Individual historical traces require the archived inputs. The offline replay reproduced all 48 listed evidence files byte for byte.

## Record history

- 2026-12-29 · Registered the comparison, cutoff, scope, methods and decision rule before evaluating the alternatives.
- 2026-12-29 · Withhold the ranges. Supply changes and differences between sites need an independent test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-window-regime-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-window-regime-20261229.json)
