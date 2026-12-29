# Does autumn require a shorter calibration history?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-turnover-20261229.html) · Temperature ranges and exposure · 2026-12-29 · completed

Shortening the interval history helps reduce excessive Feather coverage but does not fully calibrate it.

## Question

Do the most recent 20 complete lead-specific errors give better coverage and precision as the water cools?

## Method

Compare expanding current-season history with the last 20 available errors and a 2023 same-season bank centered within 21 calendar days. Use a minimum of 20 observations in each reference. Separate starting coverage from matching contributions. Keep the predeclared absolute-error rank and timing rule.

## Measured

Require 75–85% coverage on both rivers in both years for a nominal 80% day-14 interval. Width and mean interval score must not increase relative to the previous pulse interval at the same dates. Report startup separately, adverse station, month, tail and lead results, and full availability. A known calendar comparison is research evidence only.

## Results

The last 20 verified errors reduce nominal 80% Feather coverage from 90.5% to 88.1% in 2024 and from 100% to 86.4% in 2026.

Calendar conditioning alone gives 91.4% and 91.0% on the matched Feather sample. It pushes matched Sacramento coverage above 92% in both years.

## Physics

Changing release schedules and seasonal conditions can make earlier errors poor indicators of today's uncertainty.

## Prediction

Neither the shorter sample nor the calendar window satisfies the coverage and precision requirements.

## Decision

Do not replace the earlier interval solely by changing its lookback.

## Limitations

Use the earlier August–November temperature forecasts and issued GEFS inputs. No change to their mean. Develop the uncertainty methods on 2023 only. Compare 2024 and 2026 separately as known periods with the new methods frozen. Use no 2025, protected gauges, fresh downloads or operating changes. The thermal windows are observation screens without conclusions about fish presence, habitat quality or survival.

The later dates were already known from the previous model comparison. Most launches overlap. Each score retains its own common measurement support. No operational changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-turnover-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-bands-turnover-20261229.json)
