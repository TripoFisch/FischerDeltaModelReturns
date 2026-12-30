# Should weather impulses age from the moment they arrive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearpulse-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Retaining the weather confidence of each arriving impulse modestly improved both 2024 groups.

## Question

Can an updated heat-transport clock improve the 2024 forecast without borrowing another river's daily trend?

## Method

The air signal already loses influence as the site retains less of a warm pulse. Its forecast contribution is also multiplied by a taper measured from the model launch. The oldest starting anomaly and tomorrow's newly arriving air anomaly need not have aged by the same amount.

## Measured

Compare 533,569 historical hourly readings on 22,471 site-days across 142 July to November 2024 launches at six interior gauges and six river or boundary gauges. Daily errors refer to means over identical observed hours.

## Results

Registered before comparing these estimates.

The primary method with no extra weather discount lowered daily errors from 0.909°C to 0.874°C inland and 0.976°C to 0.949°C at the rivers. Its late performance did not meet the rules. The alternative with two decay factors after arrival also failed a late check.

Setting confidence at arrival reduced errors to 0.895°C inland and 0.965°C at the rivers. Day 14 improved from 1.269°C to 1.252°C and 1.258°C to 1.251°C. Five sites improved in each group and the remaining ones retained the previous forecast.

## Physics

A heat impulse reaching the water later has less time to dissipate than one delivered at launch. Confidence in its forecast can be separated from thermal decay after delivery.

## Prediction

This secondary alternative passes the initial 2024 criteria. The primary misses and the overlapping starts require more sensitivity checks.

## Decision

Carry the secondary alternative into tests of calendar sensitivity and a separate travel calculation in 2026. Leave the forecast unchanged.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Many starts share the same weather, river events and instrument readings. Atmospheric guidance uses three issued air samples per day. The 2024 statistical water model cannot establish skill of the 2026 hydraulic forecast.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_yearpulse.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:49:11.665863+00:00.
- 2026-12-30 · Carry the secondary alternative into tests of calendar sensitivity and a separate travel calculation in 2026. Leave the forecast unchanged. Recorded at 2026-12-30T17:58:17.608845+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearpulse-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-yearpulse-20261230.json)
