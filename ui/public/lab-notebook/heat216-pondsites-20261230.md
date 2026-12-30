# Is there a thermometer in the modeled pools?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondsites-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Only one located thermometer is clearly inside a closed storage-pool outline under this map test. Its position still leaves the water it samples in doubt.

## Question

Can an independent archive tell whether Franks Tract, Liberty, Mildred or the other mixed pools really warm and cool as expected?

## Method

External temperature stations in channels do not resolve a heat budget for an entire lake. A point near a reservoir may be on the flowing main stem beside it. A useful check needs a temperature series, a mapped location and geographic support within the modeled pool.

## Measured

Registered geographic coordinates, historical temperature record availability, distance to mapped edges and topology of six mapped pools.

## Results

Registered before comparing these estimates.

Of 93 water temperature series with degree Celsius units, 62 had matching mapped sites, one was listed only as a structure and 30 lacked usable coordinates. Six of ten pools have water polygons.

The Liberty Island thermometer lies 20.31 m from the mapped edge, only 5.31 m farther than the simplification tolerance. It has 1,946 usable timestamps in the seven full future windows before shortening to available meteorology. Its station name and hydraulic assignment refer to Cache Slough.

A simple crossing test would also place MAL inside Franks Tract. The nearest edge is more than 23 km away. Reject that assignment because the edge set has eight unmatched endpoints.

## Physics

A point close to a shoreline can sample a tidal connection or a storage basin. Its map position alone cannot identify the measured water.

## Prediction

No changes to forecasts or station assignments.

## Decision

Keep Liberty Island as a separate shoreline comparison. Audit disconnected polygon fragments before using map outlines as station masks.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The aggregate point archive cannot verify instrument depth or accuracy. Proximity to a mapped shore does not prove a temperature measurement represents the whole pool.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_pondsites.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:29:47.063855+00:00.
- 2026-12-30 · Keep Liberty Island as a separate shoreline comparison. Audit disconnected polygon fragments before using map outlines as station masks. Recorded at 2026-12-30T16:40:56.180975+00:00.
- 2026-12-30 · Pinned the measured outlines, generator and browser consumers to their exact source when the audit ran. Repeated the analysis from the snapshots and verified identical results.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondsites-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pondsites-20261230.json)
