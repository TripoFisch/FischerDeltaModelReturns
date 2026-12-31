# Freeze a pressure and station forecast before any test observations exist

Registered on 31 December 2026 after [the pressure and front experiments](../bay_buoyant_exchange_20261231/README.md). Keep all forecast arrays in private research storage. Only the dated receipt, input and output checksums, and aggregate scores belong in the notebook. No new production service or change to a forecast already sealed. Leave existing Delta station and salt-front locks untouched.

## One issue only

Use 06:00 UTC on 31 December 2026 as the start, readings and recorded acquisition timestamps no later than 05:00 UTC the same day, and a real-time seal strictly before 06:00 UTC. Do not forecast on a later snapshot if the inputs are incomplete. Abort on an existing artifact. Record the time of sealing and the separate digest of each private artifact. The verification period runs from 06:15 UTC on 31 December through 06:00 UTC on 14 January, with the first full day's targets available no earlier than 06:00 UTC on 1 January. There are no provisional score claims before a complete day has elapsed.

### Sensors

Use all eight USGS locations and all 13 channels of [the sensor study](../bay_buoyant_exchange_20261231/GAUGES.md). The seven-day fitting window ends strictly before the start. For each individual instrument require at least 70% valid paired temperature and conductivity readings, with the latest within six hours of the start. Keep gaps and signs. Exclude future receipts, future measurements and records stamped as received before measured. Keep only valid finite measurements at the published quarter-hour grid. Never select a method from later values.

Freeze the unchanged four-frequency fit, last reading, weekly mean, recent 25-hour mean and recentered four-frequency calculation. Include the earlier bounded weighted mixing alternative for conductance alone. The primary comparison is the four-frequency forecast against both holding and weekly mean at each sensor. Compare the alternatives without selecting a new method. Repeat temperature separately. Report missing sensors and fallback conditions.

### Pressure

From the same inputs form upper and lower density differences using the [registered pairs](../bay_buoyant_exchange_20261231/PLAN.md), with both variables and both levels required on identical timestamps. Forecast differences directly with the previous four-frequency, weekly and holding rules. Also freeze the density obtained by forecasting each gauge separately, using weighted conductance and recentered temperature. A missing pair is N/A. The preflight showed no Alcatraz updates since 27 December. Keep that pair unscored if missing. Separately test Pier 17 to Richmond as a secondary gradient with its own distance and no inference about water along a different pathway.

### Future verification

Check both the private digest and this study's receipt before any scoring. Sample the sensors and density at their exact quarter hours. Require a full day and at least 70% of each day's matching measurements to report that lead, all 14 eligible days for the full-horizon comparison, and name any incomplete day. Use identical verification times for all methods. Report root mean square errors in µS/cm, °C and kg/m³ separately. Use every sensor rather than pooling measurement counts. Any provisional readings may be revised by the provider. Do not use a missing sample as zero or interpolate a gap.
