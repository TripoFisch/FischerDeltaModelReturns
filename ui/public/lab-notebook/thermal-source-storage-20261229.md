# Can reservoir storage distinguish a dry calendar from a full reservoir?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-storage-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Both upstream reservoirs held far more water in the 2023 study season than in the two fitting years.

## Question

The 2023 water above Clear Creek was much colder than the two earlier fitting years while discharge was higher. The previous normal-season model repeatedly warmed the Sacramento too fast. Volume stored behind the dams may carry information about their available cold water and possible operations.

## Method

Acquire archived hourly CDEC sensor 15, reservoir volume at SHA and ORO for the same 2021–23 development periods. Keep raw JSON, metadata, flags and report hourly availability and seasonal changes. Convert acre-feet to cubic metres. Apply the same clock and support alternatives as the water series and compare day overlaps. Acquire 2024 and 2026 only after locking the independent challenge.

## Measured

Require 100 supported days in each fitting year and development, at least 18 readings per day. Do not infer release schedules, water quality, outlet depths or fish locations from recorded storage. Missing storage will revert to water-only forecasts. No later storage measurement may enter a forecast.

## Results

Shasta mean volume was 1.74 and 1.99 billion cubic metres in the earlier seasons and 4.60 in 2023. Oroville had 1.23 and 1.76, then 3.67.

Each reservoir supplied at least 203 supported days in each of the three calendars. The later challenge records were acquired only after the lock.

## Physics

Available volume is relevant to heat storage, but a bulk volume does not establish the temperature of the water actually withdrawn.

## Prediction

This source check does not establish forecast skill.

## Decision

Keep volume as an experimental input at launch. No update from later measured storage.

## Limitations

Sturgeon 2.1.3 research study on a new CDEC extraction for the upper Sacramento and Feather. Temperatures in degrees Celsius and discharge in cubic metres per second. Freeze historical 2021–22 fits. The 2023 calendar supports development. The 2024 and 2026 new station targets will be acquired and scored only after locking transfer scripts and choices. No 2025 or protected dates. Existing regional GEFS control forecasts and some short 2026 flow and transit records were already studied, so independence is limited to the new target comparisons. Archived measurement times, no proven receipt histories. No future releases or observations supplied to a forecast. No equivalent external water forecast. No operational changes.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-storage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-storage-20261229.json)
