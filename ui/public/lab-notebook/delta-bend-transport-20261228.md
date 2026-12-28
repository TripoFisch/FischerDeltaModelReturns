# Does carrying circulation from one bend to the next improve salt transport?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-bend-transport-20261228.html) · Delta salinity · 2026-12-28 · completed

Bend memory helped at Bacon Island twice and hurt twice. At First Mallard the simpler two-depth calculation helped more, but the result depended on the terrain reference.

## Question

Can a resolved cross section and the persistence of bend-driven circulation improve the actual network at Bacon Island, Highway 4 and the Mallard sloughs?

## Method

Compare the exact repaired control, a partition-only check with identical velocities, unequal strips with two depths, the same plus instantaneous helical flow, and the same with transported helical flow. Use measured cross sections at the 1 m reference and the 0 m reference as a static sensitivity. Use a fixed 1/7 power law and unit curvature forcing. Filter short endpoint stubs before computing curvature. Use no downstream observations to set velocities or exchange. Use the full network with the same water and external data. Recombine area-weighted concentrations with the original station operator. No new sensor offsets. Preserve each channel volume and upstream and downstream flow. Inspect differences caused by longitudinal discretisation and mixing. Test the single-bend Emmaton reach and multi-bend Highway 4 and Bacon Island together in the four river cases. Use weaker-resolution First and Second Mallard together in both reserve cases as an exploratory test. Keep Victoria Canal, Holland Cut, Middle River and broad estuary gauges unchanged. Verify unforced straight, equal geometry, symmetry, flow reversal, conservation and positivity independently.

## Measured

Compare 15-minute paired RMSE, mean bias, hold-last and 25-hour mean by the existing time bands. Report near-zero changes as such. Inspect cycle means and within-cycle errors. Primary sites are Bacon Island and First Mallard. Require lower whole-window error at the primary in every scored start, no other station worse by over 1 percent, positive finite values, relative tracer budget residual below 1 ppm, improvement beyond partition and depth controls, robustness to the depth reference and no disputed channel or sensor assignment before recommending a model change. A gain at one station or timing alone is diagnostic. No automatic promotion.

## Results

The initial run exposed an error from subdividing one donor. The later registered donor test corrected it and repeated every treatment. Both sets are archived.

With the corrected donor check, Bacon Island error moved by less than 0.02 µS/cm on every start. Emmaton improved four times by less than 0.1 µS/cm.

At First Mallard the first reference gave errors of 1.12461 and 1.08953 with depth alone versus 1.12561 and 1.09187 originally. The earlier gain disappeared at the lower reference.

No changes in whole-window wins over holding steady for the corrected memory calculation.

## Physics

Depth-dependent speeds and a closed transverse circulation conserved tracer through reversals. They did little to change the incoming salt level.

## Prediction

At Bacon Island, 98.6 to 99.8 percent of squared error was in the 25-hour block means. Holding the last reading remained closer on all four starts.

## Decision

Do not promote the bend model. Investigate the mean salt supply at junction 97 and the two paths of Holland Cut. Nothing was deployed.

## Limitations

Each case changed several reaches together. The hydraulic flow was fixed. Axial dispersion can include mixing already. The marsh bed is poorly resolved.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Observation times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_channel_shapes_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Do not promote the bend model. Investigate the mean salt supply at junction 97 and the two paths of Holland Cut.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-bend-transport-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-bend-transport-20261228.json)
