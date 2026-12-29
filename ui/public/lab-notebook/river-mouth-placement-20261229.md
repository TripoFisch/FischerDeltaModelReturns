# Are seven other discharge stations sampling the registered channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-placement-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

All eleven sensors were nearest their registered channel. One lies almost at a junction.

## Question

A point at the tip of a long polyline or some way from the channel may represent a different crossing or branch.

## Method

Use all eleven registered USGS discharge checks, the same geometry source and verified coordinate conversion as flow_truth.py. Record the projected axis fraction and off-axis distance for every gauge, alternative nearest geometry, any tied or displaced examples and orientation. Keep actual coordinates, including coordinates outside the model reach. Use midpoint and both channel ends as sensitivity checks. Reconstruct prior four stations without differences before testing the seven others.

## Measured

Keep the four development gauges separate. Test the other seven registered USGS locations using case timestamps, seven prior days of simulated water and the same 2026 analog archive. No changes in sign, no dropping distant stations from the main result, no fitting on the scored fortnight. Require at least 80% same readings in each window. Show whole, both weeks and last day, gains relative to raw water, 72-hour model and holding, counts of missed and false turns, behavior under outages, ±3% and ±15 minutes. Aim for lower mean and median error without any >5% single-site weekly or whole-window regression or increased event counts. Report physical and point diagnostics separately. Keep the 12 earlier transfer controls distinct.

## Results

Distances from the published positions to the model centerlines ranged from about 9 m at Grant Line Canal to 134 m at Jersey Point. No sign or branch was reassigned.

Old River near the Delta-Mendota Canal projected 99.2% along channel 79. The next nearest axis was less than one metre farther away. Only the 19 November start had usable discharge there. It provided 1,328 verification readings.

On the other seven sites considered together the full matched error was 79.66 at the mapped locations and 79.81 using channel midpoints. The upstream and downstream tests gave 80.56 and 79.14. Unadjusted water ranged from 171.27 to 176.04. The original four-gauge check reproduced all 444 launch sets.

## Physics

A centerline assignment says where an instrument projects in plan view. It does not establish whether the instrument represents the entire cross section or a branch.

## Prediction

Results did not justify moving every point to an end of the channel. One set of readings cannot resolve channel 79’s placement.

## Decision

Retain all original locations and the end sensitivity. Keep channel 79 explicitly uncertain.

## Limitations

A transfer site was excluded from the first four-site hydraulic readout study. Some of its records appeared in earlier station-only work. Results are means of paired site-start RMSE in m³/s. The recorded discharge sign is unchanged. A gain at a point does not move water in the model. No equivalent issued DSM2 hydrograph was used.

The transfer concerns hydraulic readout stability at other sites. Incoming observations from these stations were already used for station-only experiments. Original water, geometry and clocks were generated with historical inputs. There is no claim of a held-out issue date, external forecast comparison, or production activation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-placement-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-placement-20261229.json)
