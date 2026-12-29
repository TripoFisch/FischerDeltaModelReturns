# Which subdaily forecasts were available by the time we started?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-chronology-20261229.html) · Subdaily heat exposure at Robinson Riffle · 2026-12-29 · completed

The original forecasts and hourly support reproduced on the recorded clocks.

## Question

Can the three dated air samples per day support an hourly water-temperature trial?

## Method

Verify issue, availability timestamps and sample leads for the archived GEFS products. Verify prior and later water separation by explicitly replacing all later thermometer readings with missing values and reconstructing every issue. Reproduce the earlier 96-start daily errors and six-hour thresholds for all three summers.

## Measured

Require every air field and index no later than the start, no future measured water, and earlier comparison counts and errors within 1e-9°C.

## Results

Every launch used 45 dated air fields at six, twelve and eighteen hours after initialization for each of fifteen days. The final field was 334 hours after the water launch. Availability checks included both the field and index.

All prior daily errors matched to 1e-10°C or better. Complete observed days supplied 1,249, 1,316 and 1,274 forecast opportunities in 2023, 2024 and 2026. The 2024 and 2026 earlier exposure counts agreed exactly.

## Physics

These checks identify what could be used at the forecast time. The archive may subsequently have changed.

## Prediction

The aligned controls are suitable for comparison.

## Decision

Retain exact source timing for the hourly trial.

## Limitations

Forecast-shaped trials on 96 daily launches from August 3 through November 6 in each of 2023, 2024 and 2026. Earlier studies already inspected these measurements. Use 2023 alone for all residuals and any trial decisions. Keep the later seasons as separate transfer checks. No 2025, new weather retrieval, withheld reserve, external issued water-temperature competitor or change to live behavior. The instrument clock and observation delivery times remain uncertain. Warm exposure screens use the thermometer only and do not establish an effect on fish.

Travel times reflect assumed mean depth and area. The hour of publication of corrected water readings is unknown. The 17.5°C threshold describes only measured water exposure.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to repeat the three archived seasons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-hours-chronology-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-hours-chronology-20261229.json)
