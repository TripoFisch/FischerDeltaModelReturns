# Can the extended forecasts be reconstructed from what was known at issue?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-replay-20261229.html) · Thermal pulse season transfer · 2026-12-29 · completed

The earlier Sacramento calculation reproduces all 7,980 available comparison points exactly.

## Question

Do the archived inputs support an independent 14-day reconstruction through autumn?

## Method

Use the original upper-river fortnight estimate across eight stations. Check the earlier Sacramento branch calculation on overlapping historical starts, without supplying the summer control target to autumn. Require the exact NOAA GEFS source cycle, every weather lead initialized and archived before launch, fixed 08 UTC days and past gauged temperatures only. Repeat omitting the latest hour and testing an alternate summer clock with conservative announcement delay. Verify masked inputs and retain missing counts.

## Measured

Resolve discrepancies in clock, cycle or forecast path before comparison. The issuing agency did not publish these reconstructed water estimates. No external model win without a matching forecast.

## Results

Thirty-nine earlier starts in each year reproduce 2,590, 2,730 and 2,660 Sacramento predictions. The autumn comparison replaces the early control objective with the original seasonal model.

The new verification has 35,534 daily comparisons and 2,518 on the final day. The first, middle and final launches reproduce separately under every clock stress, and masking withheld history leaves the pulse adjustment unchanged.

## Physics

Earlier conditions can initialize a reconstruction only under the stated gauge timing assumptions. The GEFS field chronology is checked separately.

## Prediction

The reconstructed forecasts preserve the archived issue horizon. There is no paired external water forecast for these locations and dates.

## Decision

Retain chronology and baseline checks with every result.

## Limitations

Earlier spring and July findings motivated this transfer. Fall and late summer were previously used to test other models in the upper watershed. The pulse forecasts for August 1 through November 19 have not been scored in this study. Fit only on 2021 and 2022 temperature records, then apply unchanged to 2023, 2024 and 2026. Strictly no 2025, later data collection, withheld USGS, forecasts or production changes. The regional weather is archived forecast forcing. Gauge publication times remain unknown.

Overlapping day and issue counts are larger than the number of distinct events. Gauge delivery times are unknown. The baseline seasonal model has already been assessed on these calendars.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-replay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pulse-seasons-replay-20261229.json)
