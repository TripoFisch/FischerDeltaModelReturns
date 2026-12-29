# Could a change in the weather grid mimic a change in the water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-resolution-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A shift in the weather grid coincided with most of the reserved gain from using the forecast fortnight as the air reference.

## Question

Do the forecast temperature changes around day ten survive a common forecast cadence?

## Method

At each supported Alviso issue compare the 240 to 246 hour change in bilinear air temperature with all other available six-hour changes at that clock time. Report day means of native and common six-hour products and mean absolute discrepancy from the nearest grid cell. Keep the actual resolution change from 0.25 to 0.5 degrees visible.

Repeat the heat comparison on the subset of forecast leads divisible by six hours, and compare with the local and nearest-grid controls. Include the forecast period before and after the switch. Do not use the observed temperatures to modify the weather fields, or interpolate actual meteorological observations.

## Measured

If no improvement survives both grids and cadence or a late gain appears only at the switch, retain the weather comparison as unresolved. Verify all UTC and lead labels before making this comparison.

## Results

At Alviso Slough the modeled 00–06 UTC fall at the switch was 12.6°C and 15.2°C in the two 2017 issues. Similar changes occur on other evenings. The temporal change by itself does not prove a discontinuity.

The revised weather estimate changed error from 0.770 to 0.768°C before that transition and 1.024 to 0.826°C after it. The nearest-cell calculation preserved a 7.34% pooled gain. Six-hour weather throughout reduced that gain to 4.08%, below the 5% screen.

A common sampling interval retains the spatial grid change. Neither stress recovers fine-grid weather at the missing late leads.

## Physics

The air product changes spacing and interval together. A timing sensitivity cannot partition model dynamics from resolution effects.

## Prediction

Mean error improved under both forcing alternatives, with a smaller gain than required at the common interval.

## Decision

Require independent weather periods and a common cadence before accepting a long-lead weather effect.

## Limitations

Subsampling tests a change in output interval. It cannot recreate an earlier fine-grid forecast past day ten or remove the effects of model resolution.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Require independent weather periods and a common cadence before accepting a long-lead weather effect.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-resolution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-resolution-20261229.json)
