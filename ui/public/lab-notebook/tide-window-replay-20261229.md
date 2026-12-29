# What happens if we start the tide forecast a week earlier?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-window-replay-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Starting a week earlier reversed the recent advantage of the lag calculation. The guarded replay was more useful on the same recent starts.

## Question

The damped timing adjustment helped on the existing recent comparisons and hurt in 2017–18. Is the same direction visible in the previous week of each record?

## Method

Move each simulated launch back exactly 168 hours. Split the already-open 29-day histories before prediction. Give each predictor at most 22 elapsed days before its new cutoff. Leave missing slots missing and extend unsupported earlier time slots with NaN. Rebuild each method and test the exact unshifted control against the first experiment. Predict the usual 14-day duration but score only days 1–5 and 1–7 through the original launch, ending one quarter before the first original verification sample.

Compare holding, weekly, the existing smooth switch, 15-day echo with and without the agreement safeguard, the lag, damped wrong sign and final-block lag. Record which cases lack a usable prior week. Reserve the same pseudo-launches for the separately registered echo and phase combination, evaluated without tuning on the earlier results. These archival pseudo-launches share histories with the main study. No DSM2 QUAL results cover the shifted lead dates here.

## Measured

Keep the same density and 80% observation requirements, scoring the common supported clocks in days 1–5 and 1–7 with mean station RMS in µS/cm. State actual launch and latest allowed observation times in UTC for every case. Do not infer original availability from timestamps.

Do not treat earlier issue dates as independent. Require regional mean improvement on both earlier and recent groups and both bands before supporting further deployment tests. Retain the development group and any increases above 5%.

## Results

The seven-day mean RMS fell from 231.89 to 227.85 µS/cm using a lag on 120 older cases. Holding scored 367.43. Across 135 recent cases the lag raised error from 329.08 to 331.94, compared with 615.10 for holding. Guarded replay gave 323.86. Over the first five days, lag improved the older group from 211.47 to 207.10 and worsened the recent group from 323.38 to 326.43.

At Port Chicago the lag raised recent error from 1,898.76 to 1,966.90. Guarded replay reduced it to 1,801.39. August 12 and September 26 of 2026 had no eligible earlier histories.

Targets ended at the original launch. These earlier starts shared weather and observations with previous work, and no paired QUAL result exists for them.

## Physics

These shifts move the observation cutoff while preserving real tidal and freshwater changes. The underlying model remains unchanged.

## Prediction

The lag misses the shifted recent five-day and seven-day targets.

## Decision

Do not rely on lag alone. Keep both launch schedules for stress testing.

## Limitations

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

## Reproduction

Follow reproduce.md to check the public results against the evidence tables. Individual historical traces require the archived inputs. The offline replay reproduced all 48 listed evidence files byte for byte.

## Record history

- 2026-12-29 · Registered the comparison, cutoff, scope, methods and decision rule before evaluating the alternatives.
- 2026-12-29 · Do not rely on lag alone. Keep both launch schedules for stress testing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-window-replay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-window-replay-20261229.json)
