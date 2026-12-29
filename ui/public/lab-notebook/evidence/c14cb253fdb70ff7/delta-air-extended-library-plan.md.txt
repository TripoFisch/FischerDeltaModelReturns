# Can the full two-week forcing be reproduced without changing the five-day function?

Registered before evaluation on December 28, 2026 UTC.

All five extended variants passed. The smallest average relative error came from smoothing the later air anomaly over three days.

Implement only the trailing-three-day variant as a second explicit input type in the opt-in temperature module. Require one 45-field control with the same issue and provenance safeguards. Recompute all supported 336-hour forecasts and compare with the independent reconstruction and each saved daily error. Verify exact original first five days, missing cycle fallback, constant forcing, no influence from later forecast hours and the shorter input behavior.

Require maximum absolute error below 1e-9°C and unchanged short forecasts. Keep unsupported stations on the earlier reference. This is an optional research path. Do not wire it into production.

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.
