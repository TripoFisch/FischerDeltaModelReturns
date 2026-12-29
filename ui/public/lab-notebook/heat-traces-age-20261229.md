# Is the temperature miss accumulating with forecast age?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-age-20261229.html) · Forecast heat pathways · 2026-12-29 · completed

Inferring accumulated heating from the age of prior forecasts makes later errors larger.

## Question

When several earlier forecasts describe yesterday, does the miss depend on how long the water was forecast to be in transit?

## Method

Estimate the difference in error between longer and shorter forecasts on the same measured date, and separately infer a robust heating tendency by fitting errors to a saturating response over lead. Center within measured date where possible. Include controls with no tendency and a half correction. Use synthetic equal-offset and steady-forcing checks.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

The centered age effect raises daily error to 0.936°C in 2024 and 0.864°C in 2026. Halving that contribution still gives 0.750 and 0.695°C.

A fit constrained through zero raises daily error to 0.816 and 0.712°C. Its half-amplitude control also loses both years.

## Physics

Comparing forecasts for one measured day cancels a common observed offset. Different forecasts may still inherit different weather and starting water states.

## Prediction

The observed age difference does not support a continuing heating tendency.

## Decision

Reject forecast age as a standalone physical correction.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival.

The correction sees earlier prediction errors under a stated reporting delay. It uses archived predictions whose publication-time limitations still apply. Adjacent launches and weekly thermal outcomes overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-age-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-traces-age-20261229.json)
