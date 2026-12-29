# Can a latent heat flux state detect an approaching change in water temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatmemory-filter-20261229.html) · South Bay water temperature and missing heat · 2026-12-29 · completed

A sequential water and heat estimate improved when its inferred power persisted instead of fading.

## Question

Does sequentially estimating missing heating before launch outperform a fortnight heat balance?

## Method

Construct a two-state linear filter for water temperature anomaly and a persistent unknown power flux in W/m². Use daily midpoint observations of prior water after subtracting fitted solar and tide components. Condition only on the 14 previous days and their earlier GEFS reforecast. Use the two-metre heat capacity, daily mean atmospheric equilibrium and previous-water background. Propagate between midpoints using each half day’s forcing. Weekly e-folding memory and a 50 W/m² prior scale are fixed before scoring. Use a 0.5°C daily process standard deviation and a 0.25°C observation scale as working priors. Retain posterior covariance and residuals.

Compare three-day and persistent flux memory with the week. Vary measurement scale by factors of two in both directions, and test replacing the background exchange rate with the Gate calculation. Propagate coefficients directly during the forecast. Hold the exchange proxy near the prior observed launch anomaly for 168 hours as before, and separately test using the analysed state. Preserve the modelled initial value instead of replacing it with a target.

Freeze all formulas before calculation. Use the 14 days after the 15th and the 29th of November 2016, March 2017 and July 2016 and 2017, UTC. Use every earlier eligible observation from the two Alviso and two pier gauges. The known day-one, fortnight, hold, local relaxation, slow and Gate cases remain separate controls. Require lower pooled RMSE than all three of slow exchange, day-one and fortnight references in each slough and pier family, both seasons and second weeks, with no individual loss over 0.1°C against the day-one control and no additional hot or cold exposure error. Keep results against holding the latest value visible. Include late ties, alternate sensor times, freshness, native cadence, weather sampling, station flags and day exclusions. Count supported cases and raw readings. Preserve solar amplitude, four harmonic frequencies and calendar choices from the previous experiment.

## Measured

Use only 29th launch pairs with prior weather. Require posterior covariance symmetry and positive semidefiniteness. Verify translation invariance, response to both signs of constant imposed power, heat conservation and hidden targets. Uncertainty here describes a chosen process model, not calibrated error bars.

## Results

The seven-day memory scored 1.340°C and the three-day version 1.523°C on the same 15 historical launches. Holding the estimated power gave 0.913°C compared with 1.146°C for the earlier day-one control and 0.865°C for the simpler balance.

Changing the assumed thermometer error scale by half or double left 1.332 and 1.360°C respectively. The seven-day estimate with the tidal replacement rate gave 1.195°C.

Persistent power won 11 of 15 cases against the day-one control but worsened San Francisco on 29 March by 0.759°C. Hot exposure error increased by 75 degree-hours overall.

## Physics

The filter maintained covariance and numerical balance. Its working assumptions do not measure actual sensor uncertainty.

## Prediction

The seven-day hypothesis fails. Holding a power offset is promising but still loses to the simpler closure.

## Decision

Reject the selected short-memory filter for routine use. Preserve the persistent case as an alternative.

## Limitations

The prior and measurement variance choices describe a research filter. Test performance under changed priors. All outcomes have been used for earlier research, so a later independent test is required even after success.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run compare.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the selected short-memory filter for routine use. Preserve the persistent case as an alternative.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatmemory-filter-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatmemory-filter-20261229.json)
