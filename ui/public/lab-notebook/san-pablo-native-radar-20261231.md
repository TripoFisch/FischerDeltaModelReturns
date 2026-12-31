# Can a new San Pablo surface current be checked where radar still has coverage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-radar-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

The next radar archive ended at 04 UTC. The first eligible surface forecast was at 05 UTC. No target could be measured in the registered archive.

## Question

At matching times, what vector difference separates the recorded surface currents from radar? How sensitive is that answer to spatial averaging?

## Method

Independently record prospective surface predictions at the sole previously paired NDBC 2 km location in the patch, 37.909481 north and 122.447716 west. Add the correction equally through depth to the existing top two metre carrier. Retain the unmodified source outside the patch. Compare the unchanged, failed and three new fields. Treat every rejected field as a diagnostic only.

Use an area-weighted wet footprint of three kilometres around that radar point as the primary observation proxy, using equal-area subtriangles within the actual mesh. Also keep the exact central-point calculation for sensitivity. The published search radius motivates this approximation. It is not a reconstruction of the radar inversion. Require full finite source coverage over the wet support. Report unsupported hours. Never extend the 20 surface hours.

Compare identical east and north components at the exact UTC times of the NDBC West Coast 2 km source from the new dataset only. Require recorded issue preceding each target by at least one hour. No nearest times, revisions or alternate providers. Keep provider quality metadata. Report errors by time and vector root mean square differences, including any failures. With limited samples and uncertain temporal support this is only a prospective diagnostic, never sufficient to promote a model.

## Measured

Primary metric is root mean square magnitude of the paired east and north velocity errors in m/s, on the wet area proxy. Report raw paired errors, number of hours, the centre-point sensitivity, quality fields and any missing data. Use the first unchanged NDBC snapshot made available after the 06:20 UTC cycle. Include no target less than one hour after the authoritative lock. The 04 UTC forecast therefore stays unscored.

## Results

Surface estimates were fixed at 03:44:49 UTC. The new radar acquisition at 06:30:15 UTC still ended at 04 UTC.

The 04 UTC estimate was too close to its forecast receipt. All nineteen later times were missing in the next radar file. Zero paired current vectors were available.

## Physics

The footprint overlaps the patch edge. Radar can combine signals from both sides. A top-layer estimate lets us examine surface behaviour without claiming the vertical profile is observed.

## Prediction

Compare all five fields on identical measured vectors. Require a complete component pair and the correct observing site. Never infer skill at unmeasured shoals from one deep location.

## Decision

Close this single-acquisition check without an accuracy result. A later radar file cannot stand in for the registered one. Require a separately specified acquisition window for any follow-up.

## Limitations

A maximum of 19 later hours have forecast surface support and a one-hour guard. The first verification snapshot may contain only one of them. Successive hours are correlated. Radar averaging and instrument response are uncertain. Do not use this diagnostic for model selection.

## Reproduction

Run score_radar.py VERIFIED_PRIVATE_RUN NEXT_RADAR_SNAPSHOT NEW_RESULT. Reject a different source, position, merged provider, duplicate timestamp, missing forecast or altered receipt. Preserve the exact UTC labels and note the source window.

## Record history

- 2026-12-31 · Transferred the prospective protocol from the shear trial before any eligible measurements. The original and face-only fields failed physical gates and stay in this report only as rejected comparisons.
- 2026-12-31 · The later identical forecast receipt at 03:44:49 UTC determines the one-hour timing guard. The earliest admitted time is 05 UTC.
- 2026-12-31 · Reviewed the initial archive only. No substitutions were made and no velocity error was inferred.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-radar-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/san-pablo-native-radar-20261231.json)
