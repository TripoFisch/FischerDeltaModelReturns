# Can a range capture unusually warm and cold shifts without tracking yesterday's bias?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-symmetric-interval-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Reflecting group errors around zero passed the season-wide temperature range test.

## Question

An unusually quiet month can narrow signed intervals too much. Would a symmetric error distribution help?

## Method

On the same eligible records as delta-temperature-intervals, reflect each preceding residual around zero. Take the empirical order statistic at ceil(0.8 times (n+1)) of absolute errors for the 80% range, and both signs with equal probability for the temperature window. Compare six-site samples with individual gauges. Separately combine the local and group samples using one half of each empirical distribution in a symmetric interval at the nominal quantile.

## Measured

Keep all requirements from delta-temperature-intervals and delta-temperature-probability. Treat temporal dependence as a limitation on interpretation. No operational change.

## Results

The six-site approach covered 75.55% to 83.38% of supported daily means and beat the corresponding solar range in all 12 comparisons. Site-only and mixed estimates fell to 73.61% and 74.37%.

Temperature-range probabilities passed 20 of 24 comparisons with the group, 18 locally and 20 in the mixture. All missed the stricter probability gate.

## Physics

The finite order statistic gives two equally wide sides. Rapid regional warming still creates clustered misses.

## Prediction

The group interval passed the pooled checks. Local and episode-level coverage require separate examination.

## Decision

Retain only the group interval for a local implementation check. Reject changes to fish indicators.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the uncertainty checks in reproduce.md with the locked temperature estimator and exact stored weather inputs.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain only the group interval for a local implementation check. Reject changes to fish indicators.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-symmetric-interval-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-symmetric-interval-20261228.json)
