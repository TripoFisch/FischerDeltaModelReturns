# Are severe events still missed after checking the thermometer clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-gauge-20261229.html) · Feather heat · 2026-12-29 · completed

The hourly and quarter-hourly series agreed on all 31 fresh six-hour warm days with complete measurements.

## Question

How often is the river clearly beyond an exposure screen, and how often does the result turn on one sample?

## Method

Use the original forecast and hourly shape on its valid months. Compare 17.5°C and 20.5°C daily exceedances, six-hour exposure and cumulative excess degree-hours. Count misses and false alarms on complete, unflagged, 24-hour days, with margins of 0.1 and 0.3°C. Test two interpretations of daylight stamps and exclude the final hour at launch. Compare the event sensor's subhourly readings independently where possible and preserve the distinction between a second series and an independent instrument.

## Measured

Keep all observed days in the primary score. Show screened subsets explicitly and retain both missed and false warm events, event duration, nonoverlapping starts and distinct station-days. Never discard an isolated reading purely because it disagrees with the forecast.

## Results

The two series matched at 3,404 common on-hour timestamps in 2024 and 3,359 in 2026. Matching values can come from the same sensor.

Daily means from complete 24-hour and 96-reading days differed by 0.014°C and 0.035°C RMS in the late-season test. Removing readings close to the threshold still left two clear daily misses in each year.

## Physics

An intermittent sensor problem remains possible. The sampling interval alone does not explain the missed episodes.

## Prediction

The paired method missed 25 of 31 days with at least six warm hours. No missing measurement was filled for verification.

## Decision

Keep both series and all valid observations. Do not write off the missed episodes as gauge failure.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-gauge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-gauge-20261229.json)
