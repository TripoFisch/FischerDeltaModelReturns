# Does the thermal tide at the gate also carry a signal of marine water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-conductance-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The thermometer’s fitted tide could not reproduce large conductance changes at A8. A direct conductance fit also missed most of the observed swing.

## Question

Can the predictable tidal part of a local thermometer improve a two-week prediction of specific conductance near the gate?

## Method

Use the common 15-minute A8 records, sensor rules and two launches in each year from the registered temperature study. An eligible issue needs 80% primary training for both variables and 80% conductance scoring. The clock inventory allows at most one complete launch. Keep every gap visible. Use no observed future temperatures, conductivity-to-salinity conversion, outside weather or tidal boundary.

Compare holding the final conductance, the last day average and the 14-day mean with intercept plus fixed lunar harmonics, the same with the solar cycle, 48 hour relaxation of a final-day offset, and fading anomalies. As a deliberately constrained alternative estimate a single slope from the same-time relation between prelaunch conductance and the fitted local 12.420601 and 25.81934 hour thermal signal. Use only the predicted tidal component to project the fitted slope after launch. To test a changing path, instead use the signed local tidal tendency, or both tidal component and tendency.

Use common nominal bins and repeat under alternative clocks, input ages, flags and removal of isolated suspect changes. Check error in absolute units, mean, oscillation, high and low readings and late leads. Retain units of specific conductance. Do not equate temperature phase and current direction.

## Measured

Require at least two separately supported issues and lower RMSE than the last reading and the tide-only prediction on each to consider further on the evidence alone. Keep all methods descriptive when support is smaller.

## Results

Only the July 15, 2017 feeder launch had sufficient paired lookback and primary support. Its final two days were unobserved. The tidal thermal term gave 4,641 µS/cm RMSE and its tendency with or without the term gave about 4,639. Direct tidal conductance harmonics gave 4,520.

The direct mixed fit with relaxation gave 4,358 µS/cm. Holding latest gave 5,216 or 4,112 with the earlier input cutoff. The mixed fit’s standard deviation was 905 µS/cm versus 3,326 observed. Its upper-decile error exceeded 10,000 µS/cm.

The primary direct mixed bias was −3,162 µS/cm. The clock and isolated-jump tests did not restore the thermal response.

## Physics

Local heating and the passage of saline water need not share a phase at a controlled pond entrance. The measured variable is specific conductance.

## Prediction

One qualifying issue is below the requirement of two. Even that partial case lost to direct tide fitting when a thermal proxy replaced it.

## Decision

Reject use of thermometer phase as a stand-alone transport predictor. Seek feeder and pond conductance with measured exchange and full target coverage.

## Limitations

Only one side of the structure has gauges in this comparison. Solar heating, evaporation, storage, freshwater input and matrix effects can all change conductance independently of the tidal temperature cycle.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject use of thermometer phase as a stand-alone transport predictor. Seek feeder and pond conductance with measured exchange and full target coverage.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-conductance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-conductance-20261229.json)
