# Can a short thermal history improve on one last reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-timeanchor-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A day of earlier readings did not consistently recover the missing starting temperature.

## Question

Do older observations still help the solar and tidal forecast when fitted to an entire tide or a day?

## Method

The reported last temperature can reflect an isolated excursion, a tide or partial delivery of the recent observations. The current joint estimate propagates that one residual across the whole forecast. A short local fit to water temperature after removing the physical solar and tidal signals may give a more stable starting average.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

At the ten added sites, a day-long linear fit improved on the joint physical response from 0.7042°C to 0.7016°C. At the earlier six it worsened 0.5279°C to 0.5332°C.

With four hours of missing reports, the same treatment gave 0.549°C at the original six versus 0.539°C for the prior rolling calculation. Neither the median across a tide nor the more resistant slope preserved the required gains.

## Physics

A trend over a single day can mistake a changing weather front for a persistent temperature drift. Clipping the extrapolation to the earlier range does not guarantee an accurate start.

## Prediction

All 94 site and launch pairs supported both historical windows. The negative comparison was not caused by dropping incomplete gauges.

## Decision

Reject replacing the most recent credible provisional reading with a short fitted background.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_timeanchor.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:07:26.134319+00:00.
- 2026-12-30 · Reject replacing the most recent credible provisional reading with a short fitted background. Recorded at 2026-12-30T18:14:12.319387+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-timeanchor-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-timeanchor-20261230.json)
