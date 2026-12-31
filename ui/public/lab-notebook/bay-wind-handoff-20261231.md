# Can one weather field continue the Bay and coastal wind across the join?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-wind-handoff-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Where provider coverage differed, the connected transition removed an 11.05 m/s artificial disagreement at the join. The resulting tracks are very different from the control. Independent observations are still required.

## Question

How much of the disagreement remains after expressing the two forecasts on common axes? Can a spatial handoff preserve both native sources through their valid time and avoid abrupt jumps afterwards?

## Method

Keep the archived 01:15 UTC geometry and flow files as a common carrier. Use the SFBay source winds on their supplied times. Reconstruct WCOFS geographic vectors from its 30 December 03 UTC run at the original three-hour boundaries, with the NOAA formula applied before interpolation. Require the correct coordinates, angle in radians, issue hour, surface atmospheric wind and its documented reference level, signs, and U and V both present. Check the grid angle against local cell bearings. Compare unrotated fields against the archive to verify provenance.

Use as control the existing absence of a direct wind term after the Bay source ends, plus the corrected last coastal wind where the coast presently holds it. Preserve missing Bay winds as missing in meteorological scores. Test a direct transfer to the locked geographic GFS forecast and a second branch with a spatially connected transition. No supplied vector may be replaced earlier than its recorded horizon.

Use the 30 December 18 UTC GFS archive already captured at 03:52 UTC. Retain its three-hour components, interpolated in space and time. For the spatial trial decay the native-to-GFS difference over one three-hour interval. While only the coast supplies an independent vector, continue its value onto shared vertices. Afterwards decay its last discrepancy along the join. Taper each boundary adjustment to zero over one approximately four-kilometre coastal cell. Compare mixed and extended intervals separately.

Inspect orientation and velocity error separately, over all 67 shared vertices. Require unchanged supplied vectors and no more than 0.001 m/s vector error after serialization, including at the extended shared vertices. Record first-hour changes, RMS vector difference, signed circular and absolute angle difference for pairs with both speeds above 1 m/s. Numerical continuity is not a validation of weather skill.

Run the Rust tracer with the common published flow, no diffusion or waves, paired zero and one percent direct windage, on either side of the join and inside the estuary. Use multiple times around the transition and through day 14. Record displacement, exits and seam crossings. Preserve unsuccessful trajectories. This sensitivity experiment cannot validate a particular craft or establish the motion of fish.

Check the NOAA Global Drifter Program and available public regional drift records for genuine GPS observations within the mesh, including timestamps, position uncertainty, instrument type and drogue depth. Require a physical match for a trajectory comparison. Until that is established report simulated displacement and any observed track coverage separately. Do not use radar, moored buoys or navigation traffic as if they were passive drifters.

Both agency ocean headers specify surface atmospheric wind. Neither field advertises a numeric sensor elevation. Treat ten metres as the intended forcing level and state the uncertainty. Verify local bearing geometrically from the finite differences of neighbouring model coordinates. Check the east and north components with the measured-sign convention. Require all corrected source sample speeds preserved and original raw components recoverable to within 0.001 m/s. Record output and geometry hashes.

For the transition compare every hourly time from 06 UTC through the following 336 hours. Weight the local transition with a cosine taper over 4 km using the nearest shared node and a three-hour exponential decay. Force the already supplied side only to serve as the boundary condition for the unsupplied side. Maintain unchanged supplied components measured before storage rounding. The common field is used after both end.

Record one release per triangle adjacent to the 66 join edges on either side, omitting repeated cells. Add a fixed set of Bay, shoal and shelf locations selected by coordinates. Follow them on the existing regional solver at 0, 36, 46, 120 and 240 hours after the anchor. Use the available depth-mean carrier in all cases and exclude waves, storage and random diffusion to isolate windage. Tide-related differences or unresolved wakes cannot be assigned to wind alone outside this experiment.

## Measured

A complete source issue, hourly wet-grid vector support by branch, RMS seam mismatch, bearing errors, elapsed forecast age, drift distance and missing coverage. Record the start of the first genuinely changed hour for each mesh. No selection based on a single location or early samples.

## Results

Registered before collecting the prospective WCOFS subset, checking candidate seams or tracing parcels.

Sealed on 31 December at 04:17:21 UTC for a 06 UTC start. There are 337 timestamped states, the initial instant and 336 forecast hours, for 8,170 Bay and 1,217 coastal nodes. A maximum XI-axis orientation error of 0.015° across 1,276 wet cells supports the repaired basis. The supplied fields still disagree by 7.41 m/s RMS over their forty common samples.

The Bay source ends at 21 UTC on 1 January and the coastal source at 03 UTC on 2 January. During those six hours a direct switch differs by 11.05 m/s RMS and 115.15° mean absolute angle across the join. The connected switch differs by 0.000186 m/s RMS after file rounding. That agreement follows from the boundary condition.

Each of four trajectory experiments used 525 releases from 105 distinct cells at five times. One shelf request coincided with a join cell. No mass disappeared at a transfer. By hour 336 the zero-wind, repaired, direct and connected branches had 213, 13, 146 and 147 exits respectively. Every wind branch had the same positions and exits through hour 39.

At hour 72 the paired connected and control trajectories differed by 5.63 km at the median among 314 of 315 releases. At hour 336 the median was 21.64 km among 378 remaining pairs of 525 releases. The connected and direct alternatives then differed by 93 m at the median and 16.18 km at the 90th percentile. Exits materially affect these comparisons.

## Physics

A change of grid cannot change the velocity of air following the same location. Independent hydrographic forecasts can disagree, and the later one supplies wind for six hours longer. Preserve both when present. The weather perturbation applies only to floating objects. Forcing of the water itself stays identical in this controlled experiment.

## Prediction

Before 06 UTC on 31 December 2026 freeze all 336 subsequent hours, full vector forecasts at the registered sites, verification rules and provisional particle trajectories. Use only observations made strictly afterwards and at their proper height and time. Never score a simulated track against another simulation as a real drifter.

## Decision

Retain the connected branch as a private sensitivity test. The handoff is numerically continuous after the first source ends. No drift skill is established. The companion verification experiment requires observations before any weather adoption.

## Limitations

The prescribed hydrodynamic files predate the correction. This experiment isolates the direct wind contribution, without changing the historical fit or producing a new hydrodynamic forecast.

Treating surface atmospheric winds as ten-metre equivalents is an assumption for both ocean sources. The fixed one-percent windage and depth-mean moving water isolate a perturbation. Neither a particular craft nor a fish was simulated. Open exits include both the outer coast and Delta ends. Hourly counts can miss short return crossings.

## Reproduction

Use the private numerical snapshots and primary NOAA sources. Record real completion times and hashes for all frozen products.

Use the verification and offline reproduction commands in the handoff study. Confirm the locked manifest hash and issue times before reading any observation.

## Record history

- 2026-12-31 · Registered the control, two forecast continuations and physical checks before preparing the follow-up to the first 06 UTC trial.
- 2026-12-31 · The source headers establish surface atmospheric vectors, with no numerical height listed. Before loading the trial, recorded how to check the coordinate basis and documented the physical limits of a 10 m comparison.
- 2026-12-31 · Locked all wind fields, trajectory paths, controls, weather-verification code and site forecasts before the first eligible target. Closed only the numerical sensitivity part.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-wind-handoff-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-wind-handoff-20261231.json)
