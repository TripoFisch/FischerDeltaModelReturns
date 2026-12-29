# How much of the warming error is linked to June 16?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-warming-pulse-20261229.html) · Managed warming and the lower Feather · 2026-12-29 · completed

The larger mid-June assumption outweighed gains near June 1.

## Question

Does the published change specifically improve the underpredicted warm periods or create new errors elsewhere?

## Method

Separate starts whose next 14 days include June 1 warming, June 16 warming, or neither. Compare matched FTA, FOW and Gridley daily and last-lead errors and the number of affected station-days. Keep diagnostic windows even if errors move in opposite directions.

## Measured

Require lower daily and day-14 errors at FTA and across the lower Feather versus the unchanged forecast in each year. No increase in nine-station combined error or station damage over 0.05°C. No extra missed or false weekly heat calls under any of the preceding missingness and thermometer tests. Keep the same input masks and lead times. Any passing result supports future tests only.

## Results

At FTA, for starts crossing June 1, daily error fell from 1.453 to 1.316°C in 2024 and from 0.980 to 0.783°C in 2026. Across June 16 it rose from 0.676 to 1.066°C and from 0.783 to 1.336°C.

In 2026 only 65 matched Gridley opportunities covered starts spanning June 16. Their error rose from 1.136 to 1.576°C. No July-only improvement was possible with the fixed schedule.

## Physics

Changes in operating objectives need not correspond to equal physical warming at the intake.

## Prediction

The diagnostic localized the main later loss to the larger June change.

## Decision

Retain the separate transition checks.

## Limitations

Opposite-season transfer with the original 39 starts in May, June and July of each of 2023, 2024 and 2026. The lower-river verification dates and sensors were examined previously. No new source collection or actual operating records. Dates derive from DWR's historical objectives. Keep all 2025 and reserved dates excluded. No calibration or model changes.

These estimates use the older operating objectives as a scenario. No actual later gate movement entered the forecasts. Earlier-season temperatures had been examined in previous studies.

## Reproduction

Run python -B verify_final.py public then follow reproduce.md for the locked seasonal transfer.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-warming-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-warming-pulse-20261229.json)
