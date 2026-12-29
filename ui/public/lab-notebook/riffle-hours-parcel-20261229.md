# What time of day does a parcel of water warm up?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-parcel-20261229.html) · Subdaily heat exposure at Robinson Riffle · 2026-12-29 · completed

The heat calculation conserved its weights, yet temperature error increased.

## Question

Can a moving parcel explain when the river warms and cools within a day?

## Method

Integrate heat exchange over the advective residence time at fixed initial flow, using hourly sun angle and interpolated three-sample forecast air temperature. Keep mean temperature identical to the previous forecast by subtracting each projected daily mean. Use the existing conductance and heat capacity. Check steady forcing, conservation and quadrature convergence, plus half and double assumed depth.

## Measured

Primary model keeps the published bounded three-day inlet response and the earlier clear-sky daily energy estimate. Project a parcel through the assumed 0.35 square kilometre reach and 0.6 metre depth using the measured starting flow and dated GEFS air temperatures. Require no additional missed or false six-hour calls against repeating the last measured day or the earlier three-day forecast. Require lower hourly and sixth-warmest-hour root mean square errors on all leads and day 14 in both 2024 and 2026, and no new damage above 0.05°C in the seven disjoint starts or the one-hour clock checks. Weekly and consecutive-hour events are separate diagnostics. No adoption based on these previously reviewed periods.

## Results

Assumed median travel time was 2.54 hours in 2024 and 2.91 in 2026. Using 128 segments instead of 32 changed the estimated hourly heating by less than 0.00032°C in every summer.

The parcel raised hourly error from 0.998 to 1.331°C in 2024 and 1.454 to 1.648°C in 2026. Doubling assumed depth gave 1.185 and 1.509°C.

## Physics

A closed weight budget cannot validate effective depth, exposure or arrival time.

## Prediction

Both later summers failed on hourly error.

## Decision

Reject the fixed-depth parcel calculation for forecast use.

## Limitations

Forecast-shaped trials on 96 daily launches from August 3 through November 6 in each of 2023, 2024 and 2026. Earlier studies already inspected these measurements. Use 2023 alone for all residuals and any trial decisions. Keep the later seasons as separate transfer checks. No 2025, new weather retrieval, withheld reserve, external issued water-temperature competitor or change to live behavior. The instrument clock and observation delivery times remain uncertain. Warm exposure screens use the thermometer only and do not establish an effect on fish.

Travel times reflect assumed mean depth and area. The hour of publication of corrected water readings is unknown. The 17.5°C threshold describes only measured water exposure.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to repeat the three archived seasons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-parcel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-hours-parcel-20261229.json)
