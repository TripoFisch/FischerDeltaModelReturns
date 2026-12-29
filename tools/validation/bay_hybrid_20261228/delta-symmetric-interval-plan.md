# Can a range capture unusually warm and cold shifts without tracking yesterday's bias?

Registered before evaluation on December 28, 2026 UTC.

An unusually quiet month can narrow signed intervals too much. Would a symmetric error distribution help?

On the same eligible records as delta-temperature-intervals, reflect each preceding residual around zero. Take the empirical order statistic at ceil(0.8 times (n+1)) of absolute errors for the 80% range, and both signs with equal probability for the temperature window. Compare six-site samples with individual gauges. Separately combine the local and group samples using one half of each empirical distribution in a symmetric interval at the nominal quantile.

Keep all requirements from delta-temperature-intervals and delta-temperature-probability. Treat temporal dependence as a limitation on interpretation. No operational change.

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.
