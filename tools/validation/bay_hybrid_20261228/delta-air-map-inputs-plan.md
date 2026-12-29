# How much weather variation exists within the regional forecast?

Registered before evaluation on December 28, 2026 UTC.

A single interpolation point cannot distinguish inland heating from marine cooling. Can we reconstruct a coarse regional footprint without moving a thermometer?

Using the identical checksum-verified GEFS fields recover the native two-metre air values at the four corners of the original interpolation, latitudes 38 and 38.5 north and longitudes 122 and 121.5 west. Use the earlier training and all 426 five-day weather records. Match GRIB lead, control identifier, checksum and timestamps against each earlier receipt. Reproduce the original weighted mean to numerical tolerance before use. No new source or higher resolution claim.

Require agreement within 1e-9°C on every accepted record, retaining unavailable dates. Preserve the earlier history and development windows.

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.
