# Do we need forecast cloud information?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-cloud-20261229.html) · Subdaily heat exposure at Robinson Riffle · 2026-12-29 · completed

Accounting for possible cloud cover reduced the parcel error without catching the previous forecast.

## Question

How much do sunlight and air-temperature swings each change a hot-day forecast?

## Method

Compare projected heating from clear-sky sunlight, wind-independent air exchange alone, no heating cycle, a daily atmospheric range proxy for cloudiness, and fixed measured cycles. Use the same modelled daily means and test 2024 and 2026 separately.

## Measured

Primary model keeps the published bounded three-day inlet response and the earlier clear-sky daily energy estimate. Project a parcel through the assumed 0.35 square kilometre reach and 0.6 metre depth using the measured starting flow and dated GEFS air temperatures. Require no additional missed or false six-hour calls against repeating the last measured day or the earlier three-day forecast. Require lower hourly and sixth-warmest-hour root mean square errors on all leads and day 14 in both 2024 and 2026, and no new damage above 0.05°C in the seven disjoint starts or the one-hour clock checks. Weekly and consecutive-hour events are separate diagnostics. No adoption based on these previously reviewed periods.

## Results

In 2024 the incoming-air calculation alone gave 1.119°C hourly error. Sunlight alone gave 1.282°C, clear-sky heating with air 1.331°C and the atmospheric range proxy 1.233°C.

In 2026 the corresponding values were 1.465, 1.592, 1.648 and 1.546°C. A flat profile gave 1.518°C. The earlier measured pattern gave 1.454°C.

## Physics

An atmospheric temperature range cannot directly identify shade and shortwave radiation at the water surface.

## Prediction

The proposed cloud scenario remained inferior in both summers.

## Decision

Retain it as a diagnostic only.

## Limitations

Forecast-shaped trials on 96 daily launches from August 3 through November 6 in each of 2023, 2024 and 2026. Earlier studies already inspected these measurements. Use 2023 alone for all residuals and any trial decisions. Keep the later seasons as separate transfer checks. No 2025, new weather retrieval, withheld reserve, external issued water-temperature competitor or change to live behavior. The instrument clock and observation delivery times remain uncertain. Warm exposure screens use the thermometer only and do not establish an effect on fish.

Travel times reflect assumed mean depth and area. The hour of publication of corrected water readings is unknown. The 17.5°C threshold describes only measured water exposure.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to repeat the three archived seasons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-cloud-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-hours-cloud-20261229.json)
