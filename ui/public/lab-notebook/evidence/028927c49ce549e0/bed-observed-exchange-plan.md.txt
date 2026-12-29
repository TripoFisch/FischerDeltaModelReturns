# Can a conservative shear response predict the two layer reversals?

Does a delayed two-layer response recover measured opposed currents and the timing of both reversals on other dates and in other channels?

## Design

Use equal halves of the sampled vertical profile with a measured depth mean as the only time-varying driver. The upper and lower velocity corrections must exactly cancel when combined. Compare equal velocities, a fixed historical M2 lead of twenty minutes split symmetrically around the mean via a local derivative, a shared velocity and acceleration response, and the same response with a constant residual exchange. A higher-risk alternative adds a bounded memory of recent speed and flow direction to model different mixing after high speeds.

Fit shared terms only in the first fourteen days at Roe Island using the two half-profile observations. Keep the full following fortnight, Carquinez Strait, Middle Point and the Hudson separate from fitting. Use only current and preceding samples of the measured mean for the response. Discard any interval lacking the required history from all compared methods. Score half-profile velocity and opposed-direction frequency, and compare reversal timing under common event support. Count missing crossings.

## Evidence and decision

Require exact volume-weighted cancellation to 10⁻¹² m/s, no estimated velocity from a missing input, smaller layer RMS error and smaller paired reversal timing error for each direction, with at least 90% of baseline paired events and no worse missed-reversal rate on each transfer site. Record failures and unsupported events. No operational promotion is possible with an observed mean driver.

## Calendar and protection

Historical measurements only. No issued forecast, released model, geographies or raw data change. Reference ff65dbf725efdc0de619ea33758be256a3dae82b. Reserve 1–28 August 2013 UTC for NOAA SFB1323 Roe Island Channel, SFB1319 Carquinez Strait and SFB1324 Middle Point, and 1–28 September 2019 UTC for NYH1927 Hudson River Entrance. Only the schema of a separate short July 30, 2013 Roe interval was checked before registration. Use the first fourteen days of Roe for method development. Seal all direction and physics choices before scoring the second fourteen days, the other stations and the independent USGS source. The USGS release covers 2021–23. Use only August 2021, January 2022 and August 2022 for the observation-only cross-depth check, subject to archive support and previous holdout exclusions. Do not open protected 2025 or C97 observations or score an operational case. Use a single CPU and at most 2 GiB on the local compute guest. Public outputs contain derived results and receipts only.

## Limits

The observed column mean contains the same instrument readings as its component layers. This is a conditional hindcast of shear only. The mixing coefficients cannot be read as universal friction constants.
