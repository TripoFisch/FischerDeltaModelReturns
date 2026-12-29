# How much of yesterday's warm spell came from the hatchery?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-origin-20261229.html) · Subdaily heat exposure at Robinson Riffle · 2026-12-29 · completed

A recent median consistently improved hourly accuracy more than subtracting upstream shifts.

## Question

Does an upstream disturbance contaminate the apparent daily cycle?

## Method

Subtract the measured upstream temperature cycle with the sign, attenuation and lag expected from the existing travel calculation. Estimate local warming from the median of the past seven complete paired days. Compare zero lag, opposite sign, repeating the latest day, and the median of measured downstream days alone. If no complete paired day exists keep the local median, or a flat profile when even that is missing.

## Measured

Primary model keeps the published bounded three-day inlet response and the earlier clear-sky daily energy estimate. Project a parcel through the assumed 0.35 square kilometre reach and 0.6 metre depth using the measured starting flow and dated GEFS air temperatures. Require no additional missed or false six-hour calls against repeating the last measured day or the earlier three-day forecast. Require lower hourly and sixth-warmest-hour root mean square errors on all leads and day 14 in both 2024 and 2026, and no new damage above 0.05°C in the seven disjoint starts or the one-hour clock checks. Weekly and consecutive-hour events are separate diagnostics. No adoption based on these previously reviewed periods.

## Results

Daily means stayed fixed. In 2024 hourly error fell from 0.998°C using yesterday's pattern to 0.963°C using a week of recent patterns. Subtracting a lagged hatchery cycle gave 0.971°C, zero lag 0.970°C and the reversed sign 0.985°C.

In 2026 the corresponding five errors were 1.454, 1.414, 1.426, 1.424 and 1.437°C. The median increased false six-hour calls from 125 to 147.

## Physics

An upstream temperature shift is only one part of the daily shape and its arrival time is uncertain.

## Prediction

The recent median improved hourly accuracy but not all warnings.

## Decision

Retain the median alternative for a separate transfer.

## Limitations

Forecast-shaped trials on 96 daily launches from August 3 through November 6 in each of 2023, 2024 and 2026. Earlier studies already inspected these measurements. Use 2023 alone for all residuals and any trial decisions. Keep the later seasons as separate transfer checks. No 2025, new weather retrieval, withheld reserve, external issued water-temperature competitor or change to live behavior. The instrument clock and observation delivery times remain uncertain. Warm exposure screens use the thermometer only and do not establish an effect on fish.

Travel times reflect assumed mean depth and area. The hour of publication of corrected water readings is unknown. The 17.5°C threshold describes only measured water exposure.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to repeat the three archived seasons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-origin-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-hours-origin-20261229.json)
