# Can we forecast a sustained warm spell?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-duration-20261229.html) · Subdaily heat exposure at Robinson Riffle · 2026-12-29 · completed

The hourly proposal traded missed warm days for false warnings in opposite directions.

## Question

How much do missed warnings depend on brief afternoon peaks?

## Method

For complete days compare at least six hours above 17.5°C with six in a row and compare week-long exposure by total hours and degree-hours. Count distinct measured dates and both kinds of wrong call. Compare forecasts of the sixth-highest reading and daily maximum. Report raw and ±0.3°C observed-temperature stresses.

## Measured

Primary model keeps the published bounded three-day inlet response and the earlier clear-sky daily energy estimate. Project a parcel through the assumed 0.35 square kilometre reach and 0.6 metre depth using the measured starting flow and dated GEFS air temperatures. Require no additional missed or false six-hour calls against repeating the last measured day or the earlier three-day forecast. Require lower hourly and sixth-warmest-hour root mean square errors on all leads and day 14 in both 2024 and 2026, and no new damage above 0.05°C in the seven disjoint starts or the one-hour clock checks. Weekly and consecutive-hour events are separate diagnostics. No adoption based on these previously reviewed periods.

## Results

In 2024 the parcel raised six-hour misses from 89 to 101 and lowered false calls from 37 to 33. In 2026 misses fell from 124 to 71 while false calls rose from 125 to 182.

The second week's mean absolute error in warm hours increased from 5.10 to 5.88 hours in 2024 and from 8.71 to 9.30 hours in 2026. In 2026 the earlier six-hour consecutive test missed 126 against the parcel's 71.

## Physics

Duration and continuity measure different aspects of exposure. Repeated forecasts concern only ten and twenty-one observed dates respectively.

## Prediction

The original no-added-miss and no-added-false criteria failed.

## Decision

Leave warning behavior unchanged.

## Limitations

Forecast-shaped trials on 96 daily launches from August 3 through November 6 in each of 2023, 2024 and 2026. Earlier studies already inspected these measurements. Use 2023 alone for all residuals and any trial decisions. Keep the later seasons as separate transfer checks. No 2025, new weather retrieval, withheld reserve, external issued water-temperature competitor or change to live behavior. The instrument clock and observation delivery times remain uncertain. Warm exposure screens use the thermometer only and do not establish an effect on fish.

Travel times reflect assumed mean depth and area. The hour of publication of corrected water readings is unknown. The 17.5°C threshold describes only measured water exposure.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to repeat the three archived seasons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-duration-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-hours-duration-20261229.json)
