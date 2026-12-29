# Are warm-water misses caused by the daily mean or by the hours of heating?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-misses-20261229.html) · Feather heat · 2026-12-29 · completed

Most hourly error came from the forecast daily level, even outside development.

## Question

For a missed six-hour or continuous warm episode, which part of the temperature trajectory would have to change?

## Method

On complete daylight-checked records compare the selected mean plus selected daily phase, the actual mean plus predicted phase, and predicted mean plus the actual phase. Keep these two uses of future measurements diagnostic only. Split squared hourly error exactly into daily mean and within-day terms, include degree-hours, and separate warm episodes that continue from launch from those that begin afterward. Keep 2024 and 2026 water outcomes closed until the freeze.

## Measured

No component substitution that uses later observations counts as a forecast. Preserve cases where replacing either component hurts, the number of distinct target days and clearly warm readings above the threshold plus 0.3°C.

## Results

Daily means explained 86.6%, 87.7% and 90.3% of hourly squared error in the 2023, 2024 and 2026 complete four-site panels.

Using the actual daily mean for diagnosis would reduce missed six-hour warm periods from 111 to 23 in 2024 and 153 to 45 in 2026. Substituting the actual shape alone left 119 and 160 misses.

## Physics

A mean error and a zero-mean daily shape error have an exact additive squared-error budget on complete days.

## Prediction

These substitutions require later observations. Neither is counted as a forecast.

## Decision

Prioritize release-water temperature, mixing and changing operations before further phase refinements.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-misses-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-misses-20261229.json)
