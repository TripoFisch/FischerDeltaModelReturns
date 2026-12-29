# Does the slough method transfer to the same piers in a warm season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marineheat-summerpiers-20261229.html) · Water temperature on a marine edge · 2026-12-29 · completed

Previously unused summer pier data confirmed that stronger coastal replacement helps, with a different answer at each pier.

## Question

Can two additional pairs of summer forecasts test exposure to the ocean on the same lead times?

## Method

Conditional on recoverable historical NOAA observations, keep the same pier coordinates, request the July 1 through August 11, inclusive, six-minute water_temperature records at 9414290 and 9414750 in 2016 and 2017. Use two 21-day requests per station and season. At most eight public requests, at least five seconds apart and 5,000,000 bytes each. Stop on an error. No new weather, no interpolation of water targets or extra dates.

Freeze all thermal and route calculations before unsealing either pier’s July values. Check station positions and names in the metadata, status flags and Celsius units. Use the earlier four times per hour with the earlier tied sample, actual timestamps and the established coverage gates. Include the later ties, snapped quarter hours, original six-minute cadence, 45-minute stale histories, inclusive flags, alternate weather spatial and temporal sampling. Keep both annual outcomes separate before pooling.

Repeat the older controls plus the exchange and admittance candidates without tuning at the piers. Report both the previous winner slow and earlier short. If the prior comparisons are mixed, choose no release. Keep valid latitude and time offsets, individual outlier scenarios and degree-hour results.

## Measured

Apply the transfer tests to the two models chosen before the summer measurements. Compare the original slow exchange against short and the full-grid excursion and effective-depth alternatives against slow. Preserve all site/issue losses, late leads and reversals under omission of one issue. A lack of eligible July support remains unscored.

## Results

Eight NOAA windows covered two gauges in each of two summers. The original six-minute records had 100 blanks in 40,320 timestamps. The primary matched set held 10,732 readings across eight launches.

At San Francisco, slow exchange, Gate exchange and the day-one air control scored 2.279, 0.509 and 0.616°C. At Alameda they scored 1.362, 0.849 and 0.651°C.

Combined, the day-one reference scored 0.634°C. The stronger synthetic tide reached 0.621°C, but its November error rose from 0.735 to 1.057°C. The weaker tide reached only 0.947°C in July.

## Physics

The pier outcomes are consistent with unequal exposure to incoming water. Actual tidal forcing and marine temperature have not been independently established.

## Prediction

The primary exchange case passed all eight comparisons with the slower model but loses to the simpler pooled control. Later archive weather precludes an operational claim.

## Decision

Retain both sites and the adverse launches for research. Require a new independent period for any revised method.

## Limitations

Only four July dates contribute, with both stations sharing weather and meteorological uncertainty. The study uses later archives. Do not combine July and the earlier dates as independent replicates.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain both sites and the adverse launches for research. Require a new independent period for any revised method.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marineheat-summerpiers-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marineheat-summerpiers-20261229.json)
