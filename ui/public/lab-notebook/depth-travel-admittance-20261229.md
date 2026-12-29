# Can observed tidal phase improve the simulated tide without shifting the salt supply?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-admittance-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Adjusting half the difference in modeled and measured tidal response improved 89 of 122 cases compared with the earlier five-day method.

## Question

The equal mixture improved average error but hurt many surrounding gauges. Does changing just the phase, travel delay or tidal range work better?

## Method

Use the earlier seven days of each eligible gauge and the same historical fourteen-day hydraulic field. Fit combined astronomical daily and twice-daily complex responses separately to the prelaunch readings and the simulated field. Fit simultaneous linear drift to limit contamination of tidal response by the mean. Use the launches and support of the component separation trial.

For each of the two tidal bands rotate the simulated oscillation toward the observed phase, holding the simulated amplitude and background fixed. Compare full complex substitution, amplitude alone, a single travel time inferred from the semidiurnal phase for both frequencies, and a symmetric half step. Restrict the travel-time change to one hour in a separate check to avoid wrapping the salt front. Keep the earlier fading level and test the earlier constant level shift separately.

At Port Chicago the earlier survey showed a nominal and a DWR 2026 channel coordinate roughly 2.15 km apart. Use both signs of travel over that distance at external gravity-wave speeds for assumed depths of 5 and 10 m as a spatial sensitivity on the phase with the persistent shift. Do not move the actual gauge or select an axis. At the other sites those arms keep the persistent correction. Compare the observed rotation with this delay scale. Use no postissue meter values to identify phase.

## Measured

Evaluate against the previous best controls on individual launches, the three regional groups, paired QUAL and a held reading on the same clocks. Require gains over the fading correction in the wider region, strict subset and full region and inspect the two prior meter alternatives and placement uncertainty.

## Results

Equal changes to phase and amplitude lowered average 14-day error from 389 to 363 µS/cm and from 296 to 279 outside the eight flagged gauges. Five cases were more than 5% worse. Capping phase at one hour left only one such loss but averaged 378.

This half step beat DSM2 QUAL on 20 of 21 paired starts and 14 of 15 at stricter locations. October 18 at Collinsville remained 1,349 versus 1,142. The full paired error averaged 682 versus 859 for QUAL.

Port Chicago’s semidiurnal mismatch varied from about +6 to +23 to −4 minutes. Its 2.15 km positional difference implies 3.6 to 5.1 minutes of pressure-wave travel under the two depth assumptions. Neither spatial sign improved all three launches.

## Physics

Separate tidal phase and amplitude can be estimated from the prior gauge response. The position difference alone cannot explain the largest phase discrepancy.

## Prediction

Conditional on the archived hydraulic trajectory, the half step improved network averages but barely changed Port Chicago.

## Decision

Investigate retention of the initial level independently of the oscillating tide.

## Limitations

These are corrected point estimates from historical runs. A travel delay inferred from concentration can represent storage, mixing, a clock error or a geographic offset. The length and depths are for plausibility tests. They do not identify the active channel or a true tide gauge delay.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Investigate retention of the initial level independently of the oscillating tide.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-admittance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-travel-admittance-20261229.json)
