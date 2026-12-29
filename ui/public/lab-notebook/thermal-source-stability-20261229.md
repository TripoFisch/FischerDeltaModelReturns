# How dependent are the independent results on overlapping weather events?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-stability-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Summer temperature gains over holding last survived every fourteen-day offset. The spring Feather and most flow tests did not.

## Question

Successive 14-day forecasts share target days. An apparent gain may depend on the first day chosen to evaluate a sequence of independent starts.

## Method

For both primary methods on 2024 and 2026, re-evaluate every offset for nonoverlapping starts exactly 14 days apart. Show the change in RMSE against hold, daily mean and seasonal controls across offsets by reach and year. Also report whether the primary reduced error at individual gauges at each lead across all matched cases. Recompute on complete days and under the time and measurement stresses from the point study.

## Measured

Report the number of offsets with an improvement and unsupported offsets. Require all 14 offsets and all complete-day panels to improve RMSE before a robustness claim. These are sensitivity tests rather than significance estimates. Use the unchanged measurements, three controls and every check from the 2023 development plan. Record the candidate, training years, input identities and script hashes before first retrieval of these challenge targets. Replay both new years without recalibration, selection or altered gates. Keep every exploratory alternative visible. No promotion from a secondary result or from averages that fail any year, river, season, day-14, station, offset or timing protection. Do not represent this as a fully independent weather record, as the same GEFS fields were already tested elsewhere.

## Results

The temperature trial improved on all 14 offsets for both rivers each summer and on 12 of 14 in each Feather spring. At day fourteen 28 of 32 gauge, year and season comparisons beat the hold.

Flow improved only 1 of 14 offsets in the Sacramento spring of 2024 and 2 of 14 in 2026. At day fourteen, 11 of 16 gauge comparisons beat the hold.

## Physics

Offset checks avoid reusing a target inside a sequence. The alternative sequences still overlap one another.

## Prediction

The results do not meet the requirement for gains across all offsets and complete-day panels.

## Decision

Keep the original forecast and test separately on additional events.

## Limitations

Sturgeon 2.1.3 research study on a new CDEC extraction for the upper Sacramento and Feather. Temperatures in degrees Celsius and discharge in cubic metres per second. Freeze historical 2021–22 fits. The 2023 calendar supports development. The 2024 and 2026 new station targets will be acquired and scored only after locking transfer scripts and choices. No 2025 or protected dates. Existing regional GEFS control forecasts and some short 2026 flow and transit records were already studied, so independence is limited to the new target comparisons. Archived measurement times, no proven receipt histories. No future releases or observations supplied to a forecast. No equivalent external water forecast. No operational changes.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Sealed the complete inputs, methods and 2023 scores at 2026-12-29T01:27:18.995294+00:00 before first retrieving the other two station calendars.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-stability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-stability-20261229.json)
