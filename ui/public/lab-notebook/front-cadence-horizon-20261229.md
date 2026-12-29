# Can the longer tide forecast take over as the starting salt level fades?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-horizon-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Letting a longer history take over reduced fourteen-day error in both years. The blend from launch lost to the longer method at every eligible gauge in April 2018.

## Question

Our earlier gauge forecast wins in week two and the restored tide wins in days one through five. Do two different time scales help on the same readings?

## Method

This is a further diagnostic prompted by the preceding results. For each April 1 and September 1 launch only, pair the two existing sealed 15-day histories, deduplicating the one-day overlap. Use up to 28 preceding days to reproduce the historical normalfull control. Require its scores and sample counts to agree with the earlier published rows. The other four launches lack a full month so leave them out. No new dates, downloads or fitting to scores.

Start at the recent compound estimate and move continuously toward the earlier normalfull estimate with a five-day exponential. Test a slower switch that begins only after the first five days, a sharp switch after five days, a constant half blend, a faster one-day blend and the reverse choice. Compare both endpoints on common support in the first five days, fortnight, second week and final day. Require the prior calendar fit, both earlier weeks for restoration and the same measured rows as the earlier published results.

Keep all controls. Check the range under removing each site or issue from the fortnight comparisons. Compare both calendar years separately. Because the different lead performance is already known, these cases can motivate an independent design but cannot validate it.

## Measured

A useful follow-up needs lower aggregate fortnight error than both endpoints in both years and fewer large losses than the unmodified short estimate against the older method. Report unfavorable individual starts, week two and day 14. No promotion.

## Results

Recreated the historical detailed tide directly from up to 28 prelaunch days. The 467 older station and lead scores agreed within 0.0001 µS/cm. At 117 common fourteen-day starts the older estimate averaged 216.50, the recent correction 210.42 and holding 308.01. Switching gradually from launch with a five-day decay scored 196.45, a 9.3% reduction from the older method.

The gradual blend beat the older estimate on 73 of 117 starts and holding on 84. Losses above 5% against the older method fell from 60 for the recent correction to 28. The fourteen-day score improved from the older 109.22 to 97.34 in 2017 and from 382.08 to 349.44 in 2018. Omitting any single launch or station still left a lower mean error than either component.

The gradual blend reached 180.11 in days 1–5, better than the older 208.36 but worse than the recent correction at 170.36. In week two it scored 196.77 versus 206.83 for the longer estimate. On day fourteen it scored 195.64 versus 196.29. On April 1, 2018, over all fourteen days, it lost at all ten qualifying stations and scored 86.05 against 78.30 for longer history and 79.02 for holding.

Starting the transition after five days reached 188.21 over fourteen days, with 45 large losses, and 196.47 on day fourteen. A constant half blend reached 192.36, an abrupt switch 203.73, faster one-day decay 215.12 and the reverse transition 205.15. The mean gain alone cannot determine the right transition.

## Physics

Two different estimates can partially cancel each other's errors. The constant and reverse blends also improved the mean, so this test cannot identify a particular physical residence time or a unique rule.

## Prediction

The gradual and delayed variants met the exploratory two-year mean and large-loss criteria. The four launch periods and endpoint outcomes informed the test design. No independent calendar or comparable external forecast has confirmed the result.

## Decision

Preserve the from-launch and five-day-delayed rules without tuning. Require a new calendar including wet spring conditions and real publication cutoffs before considering a forecast change.

## Limitations

All four launches and endpoint outcomes were known before this test. The transition is a station forecast calculation without any new physical supply or mass balance.

The base is 17a83e937d5fdd7b732e168197863c0315de07a4. Only the 2017 and 2018 CDEC spring and late summer conductivity archives are in scope. Use the April 1 and September 1 issue clocks and the same archive 14 days earlier, March 18 and August 18. The two target intervals meet without overlap. Use a fixed eight-hour shift from local labels to UTC and test one hour earlier as a convention check. Forecast quarter hours 1 through 1344. No other field windows, 2022 or 2023 sensors, protected data, outside requests or solver runs. All later weeks were used in other studies. The earlier weeks may have supplied history there. Treat the eight as calendar transfers for this method, not untouched observations.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the from-launch and five-day-delayed rules without tuning. Require a new calendar including wet spring conditions and real publication cutoffs before considering a forecast change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-horizon-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/front-cadence-horizon-20261229.json)
