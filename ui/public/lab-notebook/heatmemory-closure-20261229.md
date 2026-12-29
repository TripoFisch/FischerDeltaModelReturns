# How much heat was missing during the fortnight before a launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatmemory-closure-20261229.html) · South Bay water temperature and missing heat · 2026-12-29 · completed

The preceding fortnight’s missing heat cut 14-day error by about a quarter, with a major miss at San Francisco.

## Question

Can the previous cycle's archived weather and measured temperature trend explain the constant heat-balance error?

## Method

Use the 29th of each month only. The preceding 15th launch supplies all 14 daily air values, every one ending by the current release. Do not use the actual launch or future water. Keep the restoration to local background and prior harmonic terms. The prior reservoir temperature proxy is the entire prior water background. Use a robust first and last full day after removing cycles and the 13 intervening days between their midpoints. Estimate the constant residual power needed to close storage and flux. Calculate the mean surface equilibrium and water temperature with half weights on those boundary days. Report the implied adjustment in W/m².

Apply the signed correction to the upcoming equilibrium with a ±150 W/m² bound. Compare no clipping, a shrinkage toward zero equivalent to a week of prior evidence, and a gain based on the simple fortnight mean without a storage term. Hold the correction or decay it over 168 hours as an independent alternative. Test a reduced or extended window by using the last 8 or all 14 days. Repeat the full correction with thermal exchange derived from the Gate. Flag unsupported gauge histories explicitly.

Freeze all formulas before calculation. Use the 14 days after the 15th and the 29th of November 2016, March 2017 and July 2016 and 2017, UTC. Use every earlier eligible observation from the two Alviso and two pier gauges. The known day-one, fortnight, hold, local relaxation, slow and Gate cases remain separate controls. Require lower pooled RMSE than all three of slow exchange, day-one and fortnight references in each slough and pier family, both seasons and second weeks, with no individual loss over 0.1°C against the day-one control and no additional hot or cold exposure error. Keep results against holding the latest value visible. Include late ties, alternate sensor times, freshness, native cadence, weather sampling, station flags and day exclusions. Count supported cases and raw readings. Preserve solar amplitude, four harmonic frequencies and calendar choices from the previous experiment.

## Measured

In addition to the common rules, require a synthetic zero residual at equilibrium, the exact sign and size for constant imposed power, and no change with a common temperature offset. Compare only the matching 29th launches. Keep earlier 15th launches unscored for this question.

## Results

On the 15 matched launches with prior weather and water, RMSE fell from 1.146°C with day-one air to 0.865°C. Holding the latest temperature gave 1.423°C. Week two fell from 1.209 to 0.960°C. The correction won 11 cases against the day-one control, 12 against holding and 14 against uncorrected slow exchange.

The direction held against the day-one reference under every clock stress and date omission. Alameda improved from 0.749 to 0.498°C. San Francisco worsened from 0.692 to 0.885°C including a 0.720°C loss on 29 March 2017. July slough error of 1.029°C remained above 0.675°C for the fortnight air method.

Without the ±150 W/m² bound RMSE reached 0.913°C. The shorter history gave 0.935°C. Mean forcing without accounting for storage gave 0.895°C.

## Physics

The net power correction combines heat, unknown source water and weather mismatch. Both summer San Francisco corrections hit the prior bound.

## Prediction

There is a useful signal on a limited and previously inspected set of dates. The earlier forecast is indispensable, so the gain cannot be applied to first launches.

## Decision

Retain the prior heat balance for independent testing. Leave the existing forecast unchanged.

## Limitations

The inferred power combines cloudiness, forecast bias, evaporation and depth or flow error. It cannot identify the missing mechanism on its own.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run compare.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the prior heat balance for independent testing. Leave the existing forecast unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatmemory-closure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatmemory-closure-20261229.json)
