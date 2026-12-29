# Can a forecast honestly describe uncertainty in a week's water highs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-uncertainty-20261229.html) · Seven-day maximum temperature · 2026-12-29 · completed

The 80% ranges reached 80.1% coverage at day 14 in 2024 and 98.6% in 2026, with mean full widths over 2°C.

## Question

Do earlier 80% ranges cover later weekly maxima and do event probabilities help?

## Method

Calibrate only on 2023 residuals at each gauge and lead. Compare an absolute-error quantile, a pooled-by-river alternative and whole-trajectory widths. Evaluate coverage and width by site, year and day 14. Use empirical residual frequencies to score the chance of crossing each Feather index against deterministic forecasts. Retain sparse cases.

## Measured

Report coverage and width together. Do not infer independent events from repeated starts or claim calibrated probabilities with sparse events.

## Results

The selected forecast's gauge-level intervals contained 205 of 256 and 140 of 142 final-week values. Wider pooled intervals reached 91.4% and 100%.

Whole-path bands covered all eight predictions in 187 of 234 complete trajectories in 2024 and 73 of 74 in 2026. Adult immigration probability error fell from 0.714 to 0.399 in 2024 but rose from zero to 0.281 in 2026.

## Physics

A common operating change or warm weather can affect several consecutive weeks and thermometers together.

## Prediction

Earlier error distributions produced wide bands and did not consistently improve crossing probabilities. Some station and lead combinations had no suitable calibration values.

## Decision

Report empirical width and coverage only. Do not claim reliable calibration or issue probabilities from a single summer.

## Limitations

Study of previous research forecasts and new post-processing using archived air forecasts and observed histories. These dates are already studied. Use 39 launches from late May through mid-July per summer, 2023 development and 2024 then 2026 blocked checks. No 2025. Standard-time hourly days end at 08 UTC. Use antecedents only through the issue stamp. No fresh blind benchmark, live warning or inference of fish presence or survival. Station temperature can differ from actual exposure.

These are overlapping replays from already studied dates. The meter readings lack publication-time snapshots and may miss a peak between hours. The temperature indices do not directly measure a fish response.

## Reproduction

Check the public evidence with python -B verify_final.py public. Use reproduce.md to replay from the earlier water archives and issued weather records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-weeks-uncertainty-20261229.json)
