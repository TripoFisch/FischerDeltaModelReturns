# Do the measured daily cycle and shared slow signal transfer to 2024?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearsignal-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The 2026 idea of sharing slow temperature changes did not transfer to the earlier statistical forecast.

## Question

Do the temperature components from 2026 still help an independently dated set of Delta and upstream forecasts?

## Method

The earlier seasonal model supplies a forecast, air-driven water memory and a guard at each instrument. It lacks hydraulic channels, net surface exchange, vertical profiles, humidity and forecast wind here. Test the components on their own terms. Three same-cycle daily air samples versus predicted water at the same hours are a sensible heat direction proxy. They cannot represent all heat fluxes.

## Measured

Compare 533,569 historical hourly readings on 22,471 site-days across 142 July to November 2024 launches at six interior gauges and six river or boundary gauges. Daily errors refer to means over identical observed hours.

## Results

Registered before comparing these estimates.

Interior daily temperature error rose from 0.909°C to 0.960°C, compared with 1.282°C for holding. In the rivers it rose from 0.976°C to 1.056°C, compared with 1.455°C for holding.

Constant decay, retaining only the local cycle and borrowing only slow changes all failed at least one predeclared requirement.

## Physics

Air colder than water is an incomplete measure of surface cooling. Borrowing changes also risks removing a genuine river signal from a model already informed by weather.

## Prediction

Beating holding was insufficient. The earlier direct weather method was stronger in both groups.

## Decision

Reject this transfer. Isolate the weather response clock and the short temperature cycle separately.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Many starts share the same weather, river events and instrument readings. Atmospheric guidance uses three issued air samples per day. The 2024 statistical water model cannot establish skill of the 2026 hydraulic forecast.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_yearsignal.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:47:15.214304+00:00.
- 2026-12-30 · Reject this transfer. Isolate the weather response clock and the short temperature cycle separately. Recorded at 2026-12-30T17:58:13.748930+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearsignal-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-yearsignal-20261230.json)
