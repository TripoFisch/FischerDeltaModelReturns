# Do the two summer temperature estimates still work in colder seasons?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-summer-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

The summer local filter improved the average, but missed the first November cooling.

## Question

Does a fading local tide and daily cycle improve both two-week station-only tests, and does the previously chosen air adjustment add anything?

## Method

Use exactly the earlier mixed_relax temperature estimator, with separate 24 and 12 hour solar terms plus 12.420601 and 25.81934 hour tidal terms. Add the past day’s mean residual decaying over 48 hours. Compare with holding the last reading, holding the last day’s mean, holding the last 14 days’ mean and the unadjusted harmonic prediction. As a stronger short-period control, repeat the final 24-hour pattern bin for bin with a final-day mean fallback for missing history.

On complete weather issues evaluate the previously frozen fortnight24 formula. Center the trailing day of forecast air on its predicted fortnight mean, relax with a 24 hour e-folding time, multiply by 0.25 and add to the local fit. Include the older first-day reference h24_0.25 as a contrast. These are historical control-member reforecasts. Score all methods on identical observed bins and report the exact counts, signed errors, RMSE and MAE per station, issue and season. Pool squared errors across common readings. Show equal launch weighting separately and compare days 1–3, 4–7 and 8–14 plus each individual day.

Use both temperature extremes, the observed upper and lower tenth within each issue, deviation from the mean and the earlier 24°C exposure indicator. Add heat and cold degree-hours beyond the launch-time historical 90th and 10th percentiles, using only supported bins. Those diagnostic thresholds do not represent a biological hazard threshold. Also report whether any measured exceedances existed.

## Measured

Require a pooled RMSE improvement over every simple reference and improvement over the strongest pooled simple reference in both seasons. Require no increase larger than 0.1°C in any site/issue or in days 8–14 in either season. Require positive support at both stations in both seasons. Assess the air method separately against mixed_relax and the same simple references. A result with an exposure regression is marked limited for biological use. Retain all losses independent of the pooled direction.

## Results

The 48-hour filter had 2.475°C pooled error versus 2.595°C holding the latest water temperature. It improved six of eight cases. November was 3.063 versus 3.015°C and March was 1.697 versus 2.094°C.

At the slough station on 29 November the error rose from 1.048 to 1.991°C. Daily-mean error contributed 2.439°C and within-day deviations 0.420°C in quadrature to the total local-filter error.

The earlier weather method scored 3.062°C on the only complete weather season in the primary study. No temperature exceeded 24°C in either season.

## Physics

Tidal and solar cycles resolve a portion of the oscillations but do not account for the average water temperature after a large cooling.

## Prediction

The primary result misses the no-season-loss rule and the 0.1°C individual forecast guard.

## Decision

Do not promote the summer result across seasons. Keep every launch and investigate long-lived thermal storage.

## Limitations

The previous summer was used to select these estimators. Season transfer checks are exploratory at a pair of neighboring gauges on four dates. No agency water-temperature forecast is available in this archive.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not promote the summer result across seasons. Keep every launch and investigate long-lived thermal storage.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-summer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-summer-20261229.json)
