# Does the extra thermal delay hold up over the longer summer series?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-buffer-recheck-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

The spring method with extra delay lost to the three-day mean in four of six summer and autumn groups.

## Question

Filtering the air signal by water retention first gave the smallest late-spring average error in both areas both years. It still lost day fourteen in 2023 against seasonal.

## Method

Repeat the frozen day-five anchored memory calculation in may_trial on the 426 summer and autumn starts. Preserve every date, weather cycle, heat coefficient and observation. Require reproduction of spring-style smoothing for all three years. Pair against seasonal, five-day air and trailing three-day smoothing.

## Measured

Require lower full and week two RMSE and MAE, no higher day fourteen RMSE or whole 90th percentile absolute error, and no station RMSE increase over 5% in each group against each reference. Show exceptions and day 14. The spring failure stands.

## Results

At 66,672 matched station-days the delayed response passed all six groups against seasonal and five against shorter weather. Compared with smoothing the river RMSE in 2024 fell from 0.9723 to 0.9677°C and interior RMSE from 0.9056 to 0.9015°C.

In 2026 river day 14 RMSE rose to 1.1615°C, against 1.1505°C with five days of weather and 1.1428°C with smoothing. In 2023 and 2026 smoothing won on whole RMSE in both areas.

## Physics

Thermal delay can carry too much of a weather episode into the next. A second lag does not always predict that timing.

## Prediction

The transfer requirement on the summer and autumn panels failed. The 2023 spring day fourteen loss also remains.

## Decision

Keep the weather alternatives in research. Do not replace three-day smoothing with extra delay.

## Limitations

Use Sturgeon 2.1.3 and the frozen 12 station temperatures, air history, short and extended inputs. Starts at 08 UTC daily July 1 through November 19 of 2023, 2024 and 2026, scored through day 14. Available water history by measurement time only, at least 18 paired hours a day. Reused development dates. No new decisions on the public model. Keep protected dates closed. Day counts and forecast tests share observations.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-29 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the weather alternatives in research. Do not replace three-day smoothing with extra delay.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-buffer-recheck-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-buffer-recheck-20261229.json)
