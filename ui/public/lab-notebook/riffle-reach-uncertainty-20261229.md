# Do 2023 residuals yield useful bounds for later riffle exposure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-uncertainty-20261229.html) · Robinson Riffle and hatchery releases · 2026-12-29 · completed

Day-14 interval coverage fell sharply in 2026.

## Question

Can the final day be accompanied by a reliable historical interval?

## Method

Use 2023 signed differences by lead for 10th and 90th percentiles. Compare empirical coverage, mean width, interval score and the probability error for daily means above 17.5°C. Preserve the count of distinct target dates. A separate held-mean method uses its own 2023 residuals.

## Measured

In both 2024 and 2026 require 75–85% coverage over the full fortnight and at day 14, a smaller interval score and no worse excursion probability score than persistence. Report the limits of calibration on overlapping water records.

## Results

The 2023 choice gave nominal 80% coverage of 85.4% and 54.2% on day 14. Its average interval width was 3.03°C. The last-mean control covered 94.8% and 65.6% at 3.25°C width.

The physical response covered 92.7% and 71.9% at day 14. No method met the predeclared checks for coverage and interval and probability scores in both periods.

## Physics

A common residual distribution overlooks unusual water changes and the dependence between successive forecasts.

## Prediction

The 2023 errors are an unreliable guide to subsequent extremes.

## Decision

Reject these bands for public uncertainty forecasts.

## Limitations

Historical research on Robinson Riffle, upstream of the Thermalito Afterbay return. Fit on 2023 alone. Keep all 96 daily starts from August 3 to November 6 inclusive in 2024 and 2026 after freezing the methods. The four 14-day windows through September 28 were previously reviewed. Later dates were available in source archives and have appeared in other lower Feather studies. No 2025, held-out reserve or future water inputs. Preserve the original model and public products.

Validation here concerns a single thermometer and historical launches. Water delivery time and actual hatchery operations are unknown. The forecast and warning checks were set before opening these transfer scores.

## Reproduction

Use python -B verify_final.py public for checksums. See reproduce.md for the 2023 fit, input seals and frozen later transfers.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-reach-uncertainty-20261229.json)
