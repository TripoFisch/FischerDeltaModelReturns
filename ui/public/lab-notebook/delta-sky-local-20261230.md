# Can local humidity and cloud cycles improve forecast water temperatures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-local-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Keeping the local humidity and cloud cycle with forecast air temperature and wind cut average water error from 1.05 to 0.86°C. It beat holding a thermometer on three of six starts and lost that overall advantage when either of two strong dates was removed.

## Question

Does a local cycle capture the humidity and cloud conditions missed by a regional weather forecast?

## Method

Preserve the forecast air temperature and wind, and test three ways to use only pre-issue local humidity and cloud history alongside the forecast.

## Measured

Temperature RMSE by station and horizon, prior-reading comparison, saturation constraints and heat residual.

## Results

Across 43,000 readings, equal-station then equal-start root mean square error was 0.8645°C with local cycles (L), 1.0511 without forecast weather and 1.2660 with full forecast weather and the same two heat laws (C). L won four of six starts against the fallback, five against C. Both gains held after deleting any one start. Each station improved against the fallback, while Mallard Island rose from 0.885°C on C to 0.905 on L.

Day one improved from 0.890 to 0.870°C, days two to seven from 0.880 to 0.769 and the second week from 1.112 to 0.872. Old River Highway 4 fell from 1.441 to 0.870°C. September 3 and October 18 worsened slightly against the fallback.

At 42,391 common times, holding the prior reading scored 0.9171°C versus 0.8664 for L, including 1.0521 against 0.8728 during week two. L lost the first three starts. Removing October 18 put L behind holding by 0.120°C, and removing November 19 put it behind by 0.011°C. This lead over persistence is fragile.

Adding forecast changes to local humidity and clouds (P) scored 0.989°C. Rescaling vapour pressure with forecast clouds (R) scored 1.181°C. Across 8,640 steps in the generated input arrays, including the unscored tail, L limited dew point at saturation 825 times. P required 649 humidity and 3,495 cloud limits. R required 668 humidity limits. The heat residual was below 3.7 parts per billion.

The independent audit reproduced coverage and equal weighting across four experiments. It rejected deliberate changes to horizon, baseline support, a control value, a lead count and a station-weighted mean.

## Physics

Local cloud and moisture cycles appear useful for the eastern Delta. Fixed cycles can still miss a changing weather front. These tests do not separate cloud and moisture effects completely.

## Prediction

The primary experiment met the preset controls against the fallback and C. Its average gain over holding is sensitive to individual starts. This is a retrospective development result, with previous access to the same water records.

## Decision

Advance local cycles to a separate date and test against persistence before considering use in operations. Do not change the live forecast from this experiment.

## Limitations

The six development cases have reconstructed flows and late observation retrievals. The GFS cycles were issued before the starts, but an issued water forecast was not recovered. Only 332 to 334 hours were scored.

Weather was sampled at one regional point. An unusually wet or dry week and an advancing front can defeat a fixed weekly cycle. The new method was designed after examining earlier errors.

## Reproduction

Follow the archived weather README. Rebuild the full controls, run local_cycles.py at the six starts, then run its verify mode and audit.py. Compare persistence only under common. Subtract the L error from the hold error for each start and take the mean of the other five for deletion checks.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Advance local cycles to a separate date and test against persistence before considering use in operations. Do not change the live forecast from this experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-local-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-local-20261230.json)
