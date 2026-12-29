# Can a longer tide record recover the missing lunar cycles without hiding reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-prediction-window-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using four weeks of earlier measurements and two additional lunar frequencies cut 14-day velocity error by 28.8%. All 27 periods improved. Missed reversals fell from 98 to 31.

## Question

Four newly tested fortnight forecasts improved when we added lunar constituents. Does a fixed frequency set work across seasons with no future column means, and how much history does it need?

## Method

Using the archived USGS upward velocity series from CM24, CM31 and TOL, start one forecast on the fifteenth at 00 UTC in each calendar month from August 2021 through December 2022. Exclude June and September 2022, already used once for a separate final test. No dates in 2023 enter this study. For each issue freeze eligible bins using only the earlier 28 days and use the same measured bin pairs for all candidates. Forecast 14 full days from the last 14 versus 28 available days with at least 80% finite paired profiles in each earlier fortnight and the target. Drop no test record based on its error. Require an actual final sample for last-reading comparison. Test the earlier five-frequency fit, adding N2, adding N2 and Q1 and an independently specified pair of compound tidal frequencies MN4 and MS4. Use exactly the previously published rates and no amplitude tuning. Use the same harmonic fit in both layers. Record daily errors, false opposing flows, detected turns, unmatched turns and 90-minute penalty as well as joint timing. Do not use clocks or water from verification in a prediction.

## Measured

Compare paired station period RMSE and squared error at matched times, counts of wins against holding and five-frequency 14-day baseline, first and second week, day 14, both ebb and flood timing, misses, opposed-flow detections and false positives. Require lower error in the median period, overall mean and final day without increasing lost turns, penalized timing, false alarms or station losses over 5%. Check uncertainty by resampling whole issue dates with a fixed seed. Report all exclusions, failures, fits with insufficient data and no paired competitor when unavailable.

## Results

At 13 issue dates the five-frequency fit improved from 0.19189 to 0.15922 m/s when the history doubled. With N2 and Q1 the corresponding changes were from 0.17392 to 0.13654. The best mean was 0.13545 using two extra compound tides but that fit missed 49 turns. All 26 available last readings lost to the longer lunar forecast.

On 641 jointly matched floods, average timing error fell from 31.36 to 19.90 minutes. On 682 jointly matched ebbs it fell from 30.37 to 15.58. Including 90 minutes for each missed turn, the averages fell from 36.68 to 23.81 and 33.05 to 17.21 minutes respectively.

On day 14 mean error fell from 0.17850 to 0.14484 m/s. Five site periods worsened by over 5% that day. The count of false opposing samples fell from 707 to 633 but increased in eight individual periods. True detections rose from 159 to 269 of 1,199.

Resampling whole issue dates placed the central 95% of the mean reduction at 0.0422–0.0657 m/s. Six other cases were prior final tests and another six overlapped them in training. Twelve more lacked sufficient observations.

## Physics

More history and a richer lunar tide each helped. A fit with slightly better mean error also missed more reversals.

## Prediction

The seven-frequency forecast gave the best combination of low aggregate error and few missed turns. Full-period improvements sometimes concealed last-day failures.

## Decision

Freeze the two added lunar components and 28-day history for a geographic test. Keep operational settings unchanged.

## Limitations

Some forecast windows share training data. The resampling range describes variation among observed dates. The measured profiles represent sampled depths at individual instruments.

These are retrospective tests of velocity forecasts from the preceding record. Historical quality-controlled time series do not prove what reached an operator in real time. Reused early periods are for development. Reserve all 2023 profiles here. This uses the same clock and sample conventions as the upstream bed study. There is no direct DSM2 forecast of these layer measurements in this record.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-prediction-window-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-prediction-window-20261229.json)
