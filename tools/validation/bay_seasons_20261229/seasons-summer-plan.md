# Do the two summer temperature estimates still work in colder seasons?

Does a fading local tide and daily cycle improve both two-week station-only tests, and does the previously chosen air adjustment add anything?

## Design

Use exactly the earlier mixed_relax temperature estimator, with separate 24 and 12 hour solar terms plus 12.420601 and 25.81934 hour tidal terms. Add the past day’s mean residual decaying over 48 hours. Compare with holding the last reading, holding the last day’s mean, holding the last 14 days’ mean and the unadjusted harmonic prediction. As a stronger short-period control, repeat the final 24-hour pattern bin for bin with a final-day mean fallback for missing history.

On complete weather issues evaluate the previously frozen fortnight24 formula. Center the trailing day of forecast air on its predicted fortnight mean, relax with a 24 hour e-folding time, multiply by 0.25 and add to the local fit. Include the older first-day reference h24_0.25 as a contrast. These are historical control-member reforecasts. Score all methods on identical observed bins and report the exact counts, signed errors, RMSE and MAE per station, issue and season. Pool squared errors across common readings. Show equal launch weighting separately and compare days 1–3, 4–7 and 8–14 plus each individual day.

Use both temperature extremes, the observed upper and lower tenth within each issue, deviation from the mean and the earlier 24°C exposure indicator. Add heat and cold degree-hours beyond the launch-time historical 90th and 10th percentiles, using only supported bins. Those diagnostic thresholds do not represent a biological hazard threshold. Also report whether any measured exceedances existed.

## Evidence and decision

Require a pooled RMSE improvement over every simple reference and improvement over the strongest pooled simple reference in both seasons. Require no increase larger than 0.1°C in any site/issue or in days 8–14 in either season. Require positive support at both stations in both seasons. Assess the air method separately against mixed_relax and the same simple references. A result with an exposure regression is marked limited for biological use. Retain all losses independent of the pooled direction.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. Keep both new seasons sealed until the primary and alternative calculations are registered and frozen. Use November as first transfer and March as a second frozen transfer. Any additional exploration after unsealing must be labeled.

## Limits

The previous summer was used to select these estimators. Season transfer checks are exploratory at a pair of neighboring gauges on four dates. No agency water-temperature forecast is available in this archive.
