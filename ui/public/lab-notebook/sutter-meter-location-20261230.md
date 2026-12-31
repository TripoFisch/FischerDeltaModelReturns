# Can gauge coordinates change the flow verdict?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-meter-location-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

At Sutter even the most favorable point between channel ends leaves 98.6% of the midpoint flow error. At Steamboat the mapped point improves level and worsens flow.

## Question

Could the disagreement between two catalog locations for each slough account for the difference between observed and predicted tide?

## Method

Keep the same six station windows, exact clean common observations and coverage gates as sutter-meter-physics-20261230. Use the original map survey axes and shoreline or their verified source equivalents. Compare map station coordinates against the current CDEC and Reclamation points. Project all three to the oriented axis, record distance, chainage, width context, wet support and adjacent reaches. Treat alternative descriptions only as possible locations, not proof of relocation.

Extract both ends from previously opened matching original and newer Sturgeon and DSM2 channel replays. Check orientation, sample timestamps and midpoint identity. Interpolate to all physically plausible locations on each reach and check the entire endpoint interval as an intentionally optimistic lower bound, recording what cannot be fixed this way. Repeat separately by week and season. Require no retiming, no sensor edits and no movement of operational gauges.

Include counts of strong reversals at which both simulated ends disagree with observed discharge and velocity. Check at ±5 m³/s and ±0.05 m/s for observations. State storage and index-velocity limitations, stations with no water polygon support, and whether midpoints are defensible.

## Measured

Mapped distances, paired flow and stage errors, weekly and seasonal direction counts and best-case endpoint interpolation.

## Results

The CDEC Sutter point lies 9.8 m outside this shoreline, 167 m upstream along the axis from the map listing. The two other points are inside mapped water. The three Steamboat points all project within 24 m of one another. The channel is about 59 to 61 m wide at Sutter and 71 to 72 m at Steamboat on this map.

Over 3,934 Sutter quarters the unchanged flow RMSE fell from 37.052 at midpoint to 36.965 m³/s at the mapped point. Even choosing the best point separately at every quarter leaves 36.529. DSM2 scored 33.249 at midpoint. Both Sturgeon ends strongly opposed velocity and discharge 540 times out of 3,907 strong readings. DSM2 did so 493 times.

At Steamboat the mapped point changed flow RMSE from 22.471 to 22.908 m³/s and relative level RMSE from 10.44 to 9.94 cm across 2,664 supported quarters. The ideal position bound is 19.642 m³/s. The November flow comparison is too thin.

## Physics

The difference between end discharges represents water stored and released along a reach. Linear interpolation allows a more realistic station position, but cannot repair a reversal shared by both ends.

## Prediction

These comparisons use historical conditions. The best point changes with measured discharge and is unavailable when issuing a forecast.

## Decision

Keep operating gauge assignments unchanged. Report uncertainty at the bank and preserve the midpoint control for comparisons. Investigate the interior channel sections, where width and effective hydraulic resistance can vary.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

A published map pin is not a measurement of the sensor mounting or its velocity correction. An interval bound is not a forecast.

## Reproduction

Run the commands in tools/validation/sutter_meter_location_20261230/README.md with the pinned network caches, regional water geometry and the five registered public pages.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated the projections and 18 model midpoints against the archived series. No coordinates were updated.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-meter-location-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-meter-location-20261230.json)
