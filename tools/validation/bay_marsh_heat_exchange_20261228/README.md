# How much could weather improve the marsh temperature estimate?

Two experiments registered December 28, 2026 UTC. For each of 25 starts at both First and Second Mallard, fit the daily change in water temperature using the gap between that day's Rush Ranch air temperature and the preceding day's water temperature. Include a constant for net unmeasured heating. Use only the preceding fourteen days. All fits had positive responses below one per day. First Mallard responded at 7.3–17.3% per day and Second at 2.8–12.3%. These are empirical rates. Advection and other sources of heating are unresolved.

## RMS errors of daily temperatures in °C

| Branch | Horizon | Hold water | Seasonal water | Repeat air | Seasonally shifted air | Measured future air, hindcast only |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| First | All | 1.441 | 1.170 | 1.610 | 1.519 | 0.520 |
| Second | All | 1.215 | 0.877 | 1.255 | 1.221 | 0.622 |
| First | Week two | 1.835 | 1.404 | 2.097 | 1.970 | 0.592 |
| Second | Week two | 1.519 | 1.045 | 1.628 | 1.580 | 0.722 |
| First | Day 14 | 2.117 | 1.371 | 2.393 | 2.213 | 0.521 |
| Second | Day 14 | 1.774 | 0.998 | 1.868 | 1.805 | 0.697 |

The two estimates available using only prior air temperatures lost. With actual future air, the hindcast errors improved substantially. No matching forecast can demonstrate that gain in advance. The [weather inventory](../bay_marsh_air_20261228/README.md) shows that every retained weather update came after the last issue. The earlier receipts were unavailable, and these 350 station-days per branch overlap in a single autumn. There is no complete paired DSM2 or full-solver sequence on this clock.

The hindcast identified ten of 31 outside-range green sturgeon input pairs at First Mallard and four of nine at Second. It produced 20 and 24 false alarms. Those pairs cover just three and one distinct outside dates. Both prior-air estimates missed every week-two outside case at both locations. Keep existing behavior and test archived issue-time air forecasts when available. These results measure environmental conditions only.

## Reproduction

Use Sturgeon 2.1.2 base `511623e1969e0cfd3aa880995c5d1310c82f4379` and the earlier local weather and temperature studies. Run `PYTHONPATH=python python -B tools/validation/bay_marsh_heat_exchange_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_marsh_heat_exchange_20261228/test_response.py`. Changing the later observed values did not alter any prior-only estimate. Both computers reproduced all scores and passed 96 checks. The guest used six seconds and 106,004,480 bytes peak memory.
