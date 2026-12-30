# Why do the tides and sediment at Turner Cut and Holland Cut disagree?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-clock-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

At Turner Cut the modeled tidal flow arrived about 86 minutes early. At Holland Cut the flow reversed close to the right times, yet simulated sediment swings made the estimates worse. Repeating the previous tide helped at just one of 31 site-periods.

## Question

Do rising and falling currents explain fast changes in the Delta's measured cloudiness, and does adding those changes improve the current sediment replay?

## Method

Use Sturgeon's existing water replays starting August 19, September 3 and 18, October 3 and 18 and November 2 and 19, 2026. Compare quarter-hour measurements at Rio Vista, Mallard Island, Holland Cut, Old River at Highway 4 and Turner Cut. Repeat the preceding 24 hours and 50 minutes of measured cloudiness by tidal phase. Compare with the last reading and the preceding 25-hour average on identical timestamps.

Score measured flow reversals at the three sites with discharge data. Require two consecutive readings either side, a complete timing window and a unique match within 90 minutes. Separately, investigate the misses by checking nearby turns within three hours and the 12-hour 25-minute component of local flow. Keep the original scores fixed.

Use the three replays with sediment inputs. Estimate suspended concentration from measured turbidity with each existing regional conversion. Within each 25-hour block, separate the error in the mean from shorter changes. Compare the modeled changes to holding the model's own block average. This diagnostic needs later values and cannot be issued as a forecast.

## Measured

The frozen archive had 15,471 optical and 6,066 discharge readings after the starts. A separate historical CDEC retrieval returned 42,852 optical and 27,717 discharge readings. Keep both vintages separate. All overlapping readings agreed to numerical precision.

The clock test required 90 of 100 previous readings, one at most an hour old, and at least 75% common test coverage. A win required lower mean absolute and root mean squared error against both controls. Report optical units separately for each site. Score sediment only in blocks with at least 90 of 100 quarters paired.

## Results

Repeating the earlier tide won 0 of 7 eligible cases in the frozen archive. In the more complete historical retrieval it won 1 of 31 overall, Rio Vista on August 19. The first week had 3 wins, the second week none. No site passed.

Holland Cut matched 371 of 371 measured reversals, Old River 179 of 217, and Turner Cut 167 of 338. At Turner Cut, the modeled 12-hour 25-minute flow component arrived 81 to 99 minutes early across all seven periods. Its median amplitude was 73.2 cubic metres per second against a measured 50.0. Median timing leads at Holland Cut and Old River were 15 and 23 minutes.

Two existing Turner Cut station positions differ by 301 feet. Using the other one altered timing by less than a minute. Moving all the way to either end of channel 172 changed timing by less than five minutes. A separate scan at Old River found 30 of 196 turns with no modeled reversal within three hours, all in the first four periods.

In 169 supported blocks with 16,868 pairs, the median share of squared error due to the average level was 62.9% across 14 site-periods. Including the simulated swings helped in six. At Holland Cut they increased squared error against the optical estimate by 63.6%, 19.3% and 41.5% in chronological order.

## Physics

The Turner Cut discrepancy is too large for either existing station distance to explain within this channel. At Holland Cut, accurate reversal timing alone is insufficient to recover local sediment changes.

## Prediction

Repeating a measured tidal day failed the registered improvement test at all five sites. The sediment block comparison measures a source of error in a replay.

## Decision

Reject a repeating tide as a stand-alone predictor. Keep the existing model. Check the gauge's channel assignment, tidal connections and temporary storage around Turner Cut. At Holland Cut, separate sediment supply and local exchange from optical sampling effects.

## Limitations

The available USGS laboratory sediment samples at these five locations through November 1 ended in 2025. The earlier November sample study found no overlap. Turbidity and discharge were measured. Concentration depends on an optical conversion, water depth and the sampling location.

The source archives overlap and the many quarter-hours in a tide are correlated. Historical retrieval does not prove availability at forecast time. Four periods lack sediment forcing. The November 19 replay ends four hours short of 14 days.

The wider window, fixed frequency and alternative position checks explain timing differences descriptively. They cannot identify the cause or justify changing a channel, an instrument clock or a deposition rate.

## Reproduction

Follow the study guide to verify the CDEC receipts, reconstruct seven flow series and the three supported sediment replays, run the six clock tests and compare the two archived result files. The report includes sparse cases, data gaps, separate time intervals and mass checks.

## Record history

- 2026-12-30 · Registered after confirming input availability and reviewing the earlier boundary, bed, sensor and measurement studies, before examining new clock outcomes.
- 2026-12-30 · Sparse frozen support justified a separate public archive vintage, registered before retrieval. The planned analysis then found fewer turns matched at Turner Cut. Registered an exploratory cross-site check to distinguish absent reversals from timing misses. No change to the scoring rule.
- 2026-12-30 · The wider window showed similar counts at Turner Cut. Added a final fixed-frequency directional check before examining phase angles. Keep it descriptive only.
- 2026-12-30 · A source check found two station distances on channel 172. Added an endpoint sensitivity check before examining channel-end timing. No alternative location is scored.
- 2026-12-30 · Completed the seven-period study and fixed-window follow-ups. Preserved both archives as separate checks. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-clock-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-clock-20261230.json)
