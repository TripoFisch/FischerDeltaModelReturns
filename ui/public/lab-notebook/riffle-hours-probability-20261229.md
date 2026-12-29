# Do the 2023 errors give useful probabilities for a long warm day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-probability-20261229.html) · Subdaily heat exposure at Robinson Riffle · 2026-12-29 · completed

The sixth-highest temperature supported an exposure forecast, but the bands transferred unevenly.

## Question

Can hourly exposure uncertainty improve when expressed through one order statistic?

## Method

Fit no parameters to later summers. Use the empirical 2023 errors in the sixth-warmest hourly reading at each lead for an 80% predictive band and chance of at least six hours exceeding 17.5°C. Compare the last measured profile and the existing inlet forecast, using matching lead and measured date.

## Measured

Require 75–85% empirical coverage, lower interval score and lower mean squared probability error than both baselines in both later summers for all days and day 14. Also report event support, width and outcome counts.

## Results

The 2023 parcel errors supplied an 80% day-14 band. It contained 80.9% of 94 observations in 2024 and 67.0% of 91 in 2026.

The day-14 probability error rose from 0.0216 to 0.0322 in 2024 and fell from 0.1173 to 0.0979 in 2026. Day-14 observed warm events numbered only four and thirteen.

## Physics

A threshold defined by six hourly readings can use the sixth-highest temperature without assuming continuity.

## Prediction

One year's errors did not provide reliable coverage or probability gains in both later years.

## Decision

Keep these uncertainty estimates out of alerts.

## Limitations

Forecast-shaped trials on 96 daily launches from August 3 through November 6 in each of 2023, 2024 and 2026. Earlier studies already inspected these measurements. Use 2023 alone for all residuals and any trial decisions. Keep the later seasons as separate transfer checks. No 2025, new weather retrieval, withheld reserve, external issued water-temperature competitor or change to live behavior. The instrument clock and observation delivery times remain uncertain. Warm exposure screens use the thermometer only and do not establish an effect on fish.

Travel times reflect assumed mean depth and area. The hour of publication of corrected water readings is unknown. The 17.5°C threshold describes only measured water exposure.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to repeat the three archived seasons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-probability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-hours-probability-20261229.json)
