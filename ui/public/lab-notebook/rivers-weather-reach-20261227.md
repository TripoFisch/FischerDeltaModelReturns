# Where does the river forecast lose the coming weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rivers-weather-reach-20261227.html) · Forecast verification · 2026-12-27 · completed

The Willamette, Green and Passaic starts held every one of 36 discharge inputs at the latest reading.

## Question

How far do upstream flow and weather forecasts drive each river, and where do the errors grow?

## Method

Check the same issued forecasts against the last reading where both were captured. Trace the actual source and continuation rules.

## Measured

River discharge RMSE, issue dates, day bands and measurement coverage.

## Results

The Willamette, Green and Passaic starts held every one of 36 discharge inputs at the latest reading.

All ten Willamette forecasts had larger errors in days 11–14 than day 1. The common-sample RMSE rose from 49.27 to 948.27 m³/s. No single start supplied more than 24% of late squared error.

Both Passaic stations worsened on four of four starts. One start contributed about two thirds of late squared error. The Green had only two starts.

The Dutch branches had 60 input entries with forecast continuation and 40 held values. The Delta included rain estimates for small tributaries.

## Physics

Continuing a flow reading misses future storms or release changes. A named forecast may also end before the river projection.

## Prediction

These are issued forecasts on the captured last-reading sample, which has fewer dates than the forecast-only report.

## Decision

Prioritize archived weather, discharge forecasts and actual release schedules. Check the short memory of the rising river separately.

## Limitations

Dates overlap. The input notes identify what each issue used. They do not establish whether another provider offered a forecast.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Raw histories stay with their custodians.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new cross-region results.
- 2026-12-27 · Results checked on 27 December UTC. Prioritize archived weather, discharge forecasts and actual release schedules. Check the short memory of the rising river separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rivers-weather-reach-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rivers-weather-reach-20261227.json)
