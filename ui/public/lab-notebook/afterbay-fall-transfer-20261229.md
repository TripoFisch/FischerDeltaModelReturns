# Does the two-pool correction still work in autumn?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-transfer-20261229.html) · Feather reservoir seasonal transfer · 2026-12-29 · completed

Splitting Thermalito Afterbay into two volumes helped in 2023 and 2026 but missed in 2024.

## Question

Can delayed heating modeled in the northern and southern pools improve previously studied forecasts on different calendar dates?

## Method

The primary candidate gives the north one third of volume and holds low-branch flow where possible. Add the difference between a serial and a single mixed reservoir to the earlier seasonal pulse prediction. Use precisely the spring physical parameters and outlet support checks. Evaluate all three years without selecting a new candidate. Compare pulse, prior annual model, current daily mean and latest reading.

## Measured

Require lower overall and day-14 temperature error at FTA and the three lower Feather stations in every year against the pulse forecast. No damage over 0.05°C at a station, aggregate regression, additional daily misses or new false alarms in the established indicator windows. Use timing, trajectory and block stress checks. Report sparse support. This historical replay cannot by itself justify production.

## Results

On the lower Feather, daily error moved from 1.0330 to 1.0211°C in 2023 and from 0.9447 to 0.9284°C in 2026. Day-14 error fell from 1.2757 to 1.2624°C and 1.0167 to 1.0104°C respectively.

In 2024 the corresponding daily error rose from 0.7906 to 0.7953°C and day 14 rose from 0.8724 to 0.8983°C. Holding the last reading gave 1.0028°C and 1.2751°C.

## Physics

Separating heat storage can change the time spent near a warm boundary. The assumed stationary heat balance may be inaccurate when releases change.

## Prediction

The extension does not meet the registered improvement requirements in every calendar period.

## Decision

Reject adoption of the fixed transfer and keep the earlier pulse for subsequent comparisons.

## Limitations

Research-only extension from 39 spring and midsummer launches to the distinct August 1 through November 19 daily starts in 2023, 2024 and 2026. None of the earlier two-pool target dates overlap the new targets. Autumn water temperatures have been studied with other forecasters. Only the new branch measurements are fresh inputs. Use pre-existing weather and station archives, new bounded CDEC release data, no USGS or 2025 data. No forecast, public model or warning change.

These dates were studied on other thermal methods. Air forcing was issued historically. Exact availability at launch of all original field observations and subsequent revisions is unresolved. No operational or biological conclusion.

## Reproduction

Use python -B verify_final.py public and the exact archived inputs and data layout in reproduce.md for numerical reproduction.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-fall-transfer-20261229.json)
