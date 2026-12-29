# Can the water-weather method run without the study files?

Registered before evaluation on December 28, 2026 UTC.

The additional calendar showed broad gains. A portable implementation must respect point-in-time data and station fallbacks.

Implement a separate opt-in numerical method that accepts the independently fitted seasonal model, retained air and water coefficients, an issue time, recent accepted water, guarded baseline inputs and a time-stamped forecast. Refit the constrained daily coefficients and two-harmonic air curve from 2021 and 2022 using the same 150-day minimum. Expose explicit replay mode for missing measurement arrival clocks. Verify the calculation hour by hour at every supported issue and station for 426 starts. Check for future inputs, stale forecasts, missing fields, corrupt clocks, changed calibration, suspect water and insufficient support.

Require agreement within 1e-9°C with the independent evaluation, no use of future observations or unreceived cycles, and unchanged fallbacks. Retain only as an optional local research method. No online ingestion, default or fish change.

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.
