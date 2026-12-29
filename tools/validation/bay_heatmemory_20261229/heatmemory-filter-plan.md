# Can a latent heat flux state detect an approaching change in water temperature?

Does sequentially estimating missing heating before launch outperform a fortnight heat balance?

## Design

Construct a two-state linear filter for water temperature anomaly and a persistent unknown power flux in W/m². Use daily midpoint observations of prior water after subtracting fitted solar and tide components. Condition only on the 14 previous days and their earlier GEFS reforecast. Use the two-metre heat capacity, daily mean atmospheric equilibrium and previous-water background. Propagate between midpoints using each half day’s forcing. Weekly e-folding memory and a 50 W/m² prior scale are fixed before scoring. Use a 0.5°C daily process standard deviation and a 0.25°C observation scale as working priors. Retain posterior covariance and residuals.

Compare three-day and persistent flux memory with the week. Vary measurement scale by factors of two in both directions, and test replacing the background exchange rate with the Gate calculation. Propagate coefficients directly during the forecast. Hold the exchange proxy near the prior observed launch anomaly for 168 hours as before, and separately test using the analysed state. Preserve the modelled initial value instead of replacing it with a target.

Freeze all formulas before calculation. Use the 14 days after the 15th and the 29th of November 2016, March 2017 and July 2016 and 2017, UTC. Use every earlier eligible observation from the two Alviso and two pier gauges. The known day-one, fortnight, hold, local relaxation, slow and Gate cases remain separate controls. Require lower pooled RMSE than all three of slow exchange, day-one and fortnight references in each slough and pier family, both seasons and second weeks, with no individual loss over 0.1°C against the day-one control and no additional hot or cold exposure error. Keep results against holding the latest value visible. Include late ties, alternate sensor times, freshness, native cadence, weather sampling, station flags and day exclusions. Count supported cases and raw readings. Preserve solar amplitude, four harmonic frequencies and calendar choices from the previous experiment.

## Evidence and decision

Use only 29th launch pairs with prior weather. Require posterior covariance symmetry and positive semidefiniteness. Verify translation invariance, response to both signs of constant imposed power, heat conservation and hidden targets. Uncertainty here describes a chosen process model, not calibrated error bars.

## Calendar and protection

Use only the historical dates and locations from the prior coastal comparison, all known development windows. No network requests, no launch or future water inputs, no 2025, C97 or reserved field periods. Use the local Proxmox research guest with one CPU and 3 GiB. Keep immutable scores and source identities, including unsupported cases. No change to any release. The historical GEFS fields used for both the current and prior fortnight were reforecast later, so no issued forecast is implied.

## Limits

The prior and measurement variance choices describe a research filter. Test performance under changed priors. All outcomes have been used for earlier research, so a later independent test is required even after success.
