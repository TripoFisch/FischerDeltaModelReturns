# Does forecast improvement survive uncertainty about the thermometers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-support-20261229.html) · Subdaily heat exposure at Robinson Riffle · 2026-12-29 · completed

The last observed hour had a large effect on the earlier repeated cycle.

## Question

Do complete unflagged readings and alternate clocks change the result?

## Method

Compare original support, complete unflagged days, equal weights per observed date and seven starts fourteen days apart. Withhold the last hour, test the alternative civil clock, and perturb both initial flows by ±5%. Inspect possible duplicate warnings from many launches for the same event.

## Measured

Primary model keeps the published bounded three-day inlet response and the earlier clear-sky daily energy estimate. Project a parcel through the assumed 0.35 square kilometre reach and 0.6 metre depth using the measured starting flow and dated GEFS air temperatures. Require no additional missed or false six-hour calls against repeating the last measured day or the earlier three-day forecast. Require lower hourly and sixth-warmest-hour root mean square errors on all leads and day 14 in both 2024 and 2026, and no new damage above 0.05°C in the seven disjoint starts or the one-hour clock checks. Weekly and consecutive-hour events are separate diagnostics. No adoption based on these previously reviewed periods.

## Results

With the final input hour removed in 2026, misses increased from 124 to 226 under the earlier rule. The parcel missed 72 with 184 false calls in that test.

Seven disjoint windows gave hourly errors of 1.258 versus 1.371°C in 2024 and 1.891 versus 2.090°C in 2026 for the earlier cycle and parcel. Varying flow by 5% did not reverse the all-start hourly loss.

## Physics

Withholding an hour can remove the entire previous cycle when that rule requires a complete day.

## Prediction

The result did not survive both calendar checks and warnings.

## Decision

Test a cycle derived from other complete days when the latest one is missing.

## Limitations

Forecast-shaped trials on 96 daily launches from August 3 through November 6 in each of 2023, 2024 and 2026. Earlier studies already inspected these measurements. Use 2023 alone for all residuals and any trial decisions. Keep the later seasons as separate transfer checks. No 2025, new weather retrieval, withheld reserve, external issued water-temperature competitor or change to live behavior. The instrument clock and observation delivery times remain uncertain. Warm exposure screens use the thermometer only and do not establish an effect on fish.

Travel times reflect assumed mean depth and area. The hour of publication of corrected water readings is unknown. The 17.5°C threshold describes only measured water exposure.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to repeat the three archived seasons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-hours-support-20261229.json)
