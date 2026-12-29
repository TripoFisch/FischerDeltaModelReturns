# How much heat was missing during the fortnight before a launch?

Can the previous cycle's archived weather and measured temperature trend explain the constant heat-balance error?

## Design

Use the 29th of each month only. The preceding 15th launch supplies all 14 daily air values, every one ending by the current release. Do not use the actual launch or future water. Keep the restoration to local background and prior harmonic terms. The prior reservoir temperature proxy is the entire prior water background. Use a robust first and last full day after removing cycles and the 13 intervening days between their midpoints. Estimate the constant residual power needed to close storage and flux. Calculate the mean surface equilibrium and water temperature with half weights on those boundary days. Report the implied adjustment in W/m².

Apply the signed correction to the upcoming equilibrium with a ±150 W/m² bound. Compare no clipping, a shrinkage toward zero equivalent to a week of prior evidence, and a gain based on the simple fortnight mean without a storage term. Hold the correction or decay it over 168 hours as an independent alternative. Test a reduced or extended window by using the last 8 or all 14 days. Repeat the full correction with thermal exchange derived from the Gate. Flag unsupported gauge histories explicitly.

Freeze all formulas before calculation. Use the 14 days after the 15th and the 29th of November 2016, March 2017 and July 2016 and 2017, UTC. Use every earlier eligible observation from the two Alviso and two pier gauges. The known day-one, fortnight, hold, local relaxation, slow and Gate cases remain separate controls. Require lower pooled RMSE than all three of slow exchange, day-one and fortnight references in each slough and pier family, both seasons and second weeks, with no individual loss over 0.1°C against the day-one control and no additional hot or cold exposure error. Keep results against holding the latest value visible. Include late ties, alternate sensor times, freshness, native cadence, weather sampling, station flags and day exclusions. Count supported cases and raw readings. Preserve solar amplitude, four harmonic frequencies and calendar choices from the previous experiment.

## Evidence and decision

In addition to the common rules, require a synthetic zero residual at equilibrium, the exact sign and size for constant imposed power, and no change with a common temperature offset. Compare only the matching 29th launches. Keep earlier 15th launches unscored for this question.

## Calendar and protection

Use only the historical dates and locations from the prior coastal comparison, all known development windows. No network requests, no launch or future water inputs, no 2025, C97 or reserved field periods. Use the local Proxmox research guest with one CPU and 3 GiB. Keep immutable scores and source identities, including unsupported cases. No change to any release. The historical GEFS fields used for both the current and prior fortnight were reforecast later, so no issued forecast is implied.

## Limits

The inferred power combines cloudiness, forecast bias, evaporation and depth or flow error. It cannot identify the missing mechanism on its own.
