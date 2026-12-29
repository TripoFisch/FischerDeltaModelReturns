# Does the apparent regional footprint repeat across years?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-spatial-regularity-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The strongest weather contribution repeated for eight of ten calibrated stations.

## Question

A fitted footprint can chase weather noise in one of the two calibration years.

## Method

Compare the unmodified approach to a uniform mean of the four corners and an equal blend of the original and four-corner fitted forecasts. Separately fit 2021 and 2022 using their own training days for each air curve. Compare which corner supplies most of the response in each year. Report the response of each station. Do not select a method station by station.

## Measured

Use delta-air-footprint for both forecast alternatives. Do not interpret a station footprint as persistent if the strongest forcing point differs across training years or total air gain vanishes. Preserve location uncertainty.

## Results

The two earlier training years agreed on the strongest corner at LIS, VER, MRZ, MAL, RVB, HOL, OH4 and TRN.

Uniform exposure raised mean relative error by 0.042%. A blend of the four-corner estimate and the original forecast reduced it 0.0075%. Both passed only one of six checks.

## Physics

The response to a grid point can be shared among stations. The coefficients do not locate instruments or imply a measured air corridor.

## Prediction

Repeated selection of one point did not establish forecast gains.

## Decision

Reject both changes. Leave the station geometry and operational inputs untouched.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both changes. Leave the station geometry and operational inputs untouched.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-spatial-regularity-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-spatial-regularity-20261228.json)
