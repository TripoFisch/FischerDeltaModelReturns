# Can prior years supply a usable seasonal baseline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-archive-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Ten of twelve stations supported an independent seasonal calibration.

## Question

How much independent background temperature is available before every test?

## Method

Request the same twelve public California Department of Water Resources temperature series from the historical CDEC endpoint used for the transfer trial. Verify units, times, identifiers, flags, plausible ranges, overlaps, duplicates and missing dates. A day needs at least 18 observations. Estimate an annual plus semiannual climatology by least squares at UTC days beginning at 08. Require three years of seasonal support per site.

## Measured

No substitution from verification years or other stations. Any unqualified site reverts to the guard. Save checksums and compact hourly inputs. No score claim from coverage.

## Results

The study compiled 176 public responses from 2019 through 2022. Each required three years with 60% of the days in each quarter of the sampled season and 18 hourly observations per accepted day.

Freeport and BDL lacked that support and retain their guarded forecasts. The archived windows run from January through early December.

## Physics

Historic seasonal water temperature gives a station-specific background and its between-year spread.

## Prediction

No measured forecast gain follows from coverage alone.

## Decision

Retain the ten supported histories and two explicit fallbacks.

## Limitations

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the ten supported histories and two explicit fallbacks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-archive-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-archive-20261228.json)
