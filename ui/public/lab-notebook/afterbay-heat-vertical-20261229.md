# Does slower exchange with the surface change the forecast below Thermalito?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-vertical-20261229.html) · Feather reservoir heat transport · 2026-12-29 · completed

A separate surface layer reduced the error of the direct two-pool calculation but did not match the existing forecast.

## Question

Would transfer of heat through a warm upper layer instead of instantaneous vertical mixing improve the predictions?

## Method

Move water through the deeper layer while the atmosphere heats the upper layer. Apply equal-and-opposite internal heat fluxes at fixed fractions of nominal storage per day. Compare strong, intermediate and weak exchange with upper storage of one quarter or half. Test one and two pools. Solve the stationary initial condition without using measured surface temperatures. Reject unreasonable initial states and preserve the original forecast where unsupported.

## Measured

Require improvement in full and final-day root mean square error at FTA and across the three lower Feather sites, no worsening in the nine-site aggregate, no site more than 0.05°C worse and no additional weekly warm misses or false alarms in each later summer. Retain timing, coverage and uncertainty checks. Gains on reviewed dates alone require a new test before deployment.

## Results

The coupled lower-layer pathway gave daily errors of 0.886 and 1.021°C across three sites in 2024 and 2026. Complete mixing in each pool gave 1.048 and 1.262°C.

An isolated difference using the same vertical exchange still raised confirmed warm misses from 70 to 75 in 2024 and 60 to 74 in 2026.

## Physics

A warm surface can coexist with cooler throughflow. The two-layer representation prescribes where moving water travels, with no direct measurement of withdrawal depth.

## Prediction

Neither its direct forecast nor the isolated vertical correction meets the full temperature and warning requirements.

## Decision

Do not adopt the assumed mixing depth or exchange rate.

## Limitations

Historical forecast reconstruction using the earlier California release and temperature archives, NOAA GEFS control air and 39 launches in each of 2023, 2024 and 2026. Dates and known warm days have been studied. Satellite evidence informs the physical hypothesis only. No image, future reading, year-specific tuning, 2025 data or held-back date enters a predictor. The stations cannot establish actual storage geometry, exchange, inlet or discharge temperature, management action or animal response. Local research only.

Calibration and transfer dates were previously reviewed. Model storage and heat fluxes are idealized. A comparison on calendar days cannot verify real-time observation delivery, release depth or biological effects.

## Reproduction

Run python -B verify_final.py public to check the evidence. See reproduce.md for the offline numerical checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-vertical-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-heat-vertical-20261229.json)
