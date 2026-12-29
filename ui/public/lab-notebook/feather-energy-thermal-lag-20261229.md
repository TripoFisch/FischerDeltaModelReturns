# Can a lagged radiation response improve the shape of a warm day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-thermal-lag-20261229.html) · Feather heat · 2026-12-29 · completed

A solar timing lag barely changed hourly error and did not improve sustained warnings.

## Question

Can water or shallow thermal storage shift the afternoon peak even when the predicted daily mean is unchanged?

## Method

Keep the earlier selected daily prediction fixed. On the four radiation launches reconstruct uniform six-hour incident flux intervals and a daylight-shaped alternative with the same energy. Filter each with one, three and six hours of response memory. Test the anomaly relative to the initial day, an anomaly relative to a fixed clear-sky shape and an amplitude-preserving direct thermal template. Keep daily water means unchanged, use fixed effective-depth scenarios, and select the lowest common 2023 hourly RMSE. Compare on complete days, including the measured minimum, maximum and number of consecutive warm hours. There are no direct bed temperatures.

## Measured

Require lower hourly and maximum-temperature error and fewer missed and false sustained warm exposures on matching dates. Treat the filters as effective thermal response checks. No substrate attribution or hazard advice.

## Results

Of 42 development alternatives, an hour of lag relative to starting radiation at an illustrative two-metre depth gave 1.7678°C against 1.7680°C.

On complete transfer days the hourly scores moved from 1.1757 to 1.1758°C and from 0.9484 to 0.9480°C. The sustained 17.5°C misses remained five and twenty.

## Physics

Rearranging heat in the day preserves the modeled mean. A coarse radiation product and assumed mixed depth cannot establish local bed heat.

## Prediction

Peak RMSE improved slightly on transfer but the hourly ranking changed sign, with no gain in the sustained events.

## Decision

Reject a timing-only correction. Keep the energy comparison separate.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-thermal-lag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-thermal-lag-20261229.json)
