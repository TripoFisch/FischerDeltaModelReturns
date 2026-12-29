# Can a turning nose recover both the speed and the order of stratified releases?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-stratified-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Taiwan’s stratified releases distinguish fast fronts from good predictions of how speed varies between releases.

## Question

Wu and Dai observed both slower and faster lock currents than for the uniform reference.

## Method

Evaluate the exact same vertical-plane model on all 50 release settings. Use the 2.5–6 second speed and 3–5 s guard. Preserve depth-integrated buoyancy when a layer intersects a cell. Compare overall mean absolute error, bias, direction by upper mass share, rank across all releases, and inside published scatter. Separate the homogeneous case. Quantify sensitivity to density ratios outside Boussinesq support. Do not let a speed offset or selected time interval correct individual observations.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

Across all 50 releases the original slice had mean absolute error 0.00660 m/s and rank correlation 0.828. All 50 speeds were high and only one fell in its measured scatter. The homogeneous A1 speed was 0.13684 against 0.132 m/s.

When the upper part held over half the excess mass, speed error averaged +0.00902 m/s across 26 trials, compared with +0.00398 on 24 others. At 96 free-slip cells the eight trials with lower density contrast above 10% averaged +0.0266, versus +0.0140 elsewhere. The Boussinesq approximation is suspect for those eight.

The no-slip check went from 0.02017 to 0.00485 to 0.00219 m/s. At 96 cells rank was 0.940 and 18 of 50 were inside the scatter. Repeating on 3 to 5 seconds gave 0.00212 m/s and 21 inside. At the same grid without wall friction the primary error was 0.01601 with no hits.

## Physics

An upper supply of density affects the current even at similar average buoyancy. Both the bed and vertical acceleration matter.

## Prediction

The best diagnostic still misses most reported intervals and changes with the grid. The early and middle intervals use the same releases.

## Decision

Carry wall friction as an explicit test and require independent hydraulic support. Do not transfer its inferred magnitude to a river.

## Limitations

These errors concern laboratory reconstructions. Uncertain gate kinematics, two-dimensional flow and the simplifying density approximation limit transfer.

The Dutch figures and the Rome and Taiwan tables were read before specifying this experiment. No laboratory value is a modern Bay station. Fixed idealized conditions, two spatial dimensions and no field coefficients fitted. Validate transfer in an independent facility before relying on a result.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-stratified-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-stratified-20261229.json)
