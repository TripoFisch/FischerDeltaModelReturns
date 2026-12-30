# Can a tidal temperature swing matter even where salt barely varies?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-buoyancy-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The measured temperature swing alone rarely reached the density effect of half a unit of salinity. Neither model captured the few large swings.

## Question

How large is the measured daily thermal density range compared with the density change from half a unit of salinity? Can the model anticipate that range without observing future salt?

## Method

A temperature contrast affects water density even when no separate saline end member is present. A fixed freshwater reference isolates thermal buoyancy and allows observation at gauges with little conductance coverage. Temporal change at a single sensor does not demonstrate simultaneous stratification.

## Measured

At the six gauge locations compare thermal density ranges of accepted temperatures in 25-hour blocks using identical times for the simulated channel, point estimate and held reading.

## Results

Registered before comparing these estimates.

The comparison retained 475 disjoint 25-hour blocks. One freshwater case out of 475 exceeded the comparison level. It was at Beldon Landing. At fixed background salinity of 10 psu there were three such cases. Contracting the temperature range by up to 0.2°C left one in each calculation. There were none for the interquartile range.

Freshwater range error was 0.05182 kg/m³ for the channel model, 0.05293 for the point estimate and 0.13016 for holding. The point estimate had a negative bias of 0.01191 kg/m³. It beat both alternatives on three of seven dates and two of six station means.

The estimated span at 10 psu missed by 0.05788 kg/m³ against 0.05659 for the channel and 0.14039 for holding. The middle half of observations improved slightly with the point treatment but failed the five-start test in both cases.

## Physics

These gauges usually showed less variation from heating than the nominal 0.5 psu comparison. This says little about shallow margins or vertical separation at an instant.

## Prediction

The point treatment lost the primary comparison in both scenarios. A constant forecast mathematically has no within-day variation.

## Decision

Reject substituting the point estimate for direct channel temperature in the density diagnostic. Keep the missed large variations visible.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The reference salinities are scenarios, without a later salt measurement. There is no observation of a density profile in this check.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_buoyancy.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:52:11.450115+00:00.
- 2026-12-30 · Reject substituting the point estimate for direct channel temperature in the density diagnostic. Keep the missed large variations visible. Recorded at 2026-12-30T15:55:33.897445+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-buoyancy-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-buoyancy-20261230.json)
