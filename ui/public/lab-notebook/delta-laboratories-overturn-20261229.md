# Does the freely turning nose of a gravity current need vertical momentum?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-overturn-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A vertical slice reproduced the four measured Rome front speeds much more closely than the original depth layers.

## Question

Long-wave layers conserve salt but have been much too slow in both short and long laboratory locks.

## Method

Build a separate two-dimensional vertical-plane Boussinesq prototype. Closed, flat, initially resting fluid. Evolve salinity with conservative limited fluxes, vorticity with buoyancy, diffusion and transport, and a streamfunction solved from vorticity. No observed velocities used as a closure. Verify a blank, left-right reflection and buoyancy scaling. Audit salt, energy, positivity, divergence and near-bed speed. Score the four releases at Rome and compare to the long-wave baseline at equal detector times. Hold the laboratory narrative fixed across grid refinements.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

Mean absolute speed error for the 1% leading edge over the measured interval was 0.00335 m/s, compared with 0.09186 for the original two layers at 25 mm spacing. The original and the slice use different grids. The 24-cell vertical slice ranked the four observations in order and averaged +0.00136 m/s signed error.

The blank current stayed below 7 × 10⁻¹⁶ m/s. Reflection and the undriven scalar checks differed by less than 4 × 10⁻¹⁵. The buoyancy similarity check passed. Across the full tank suite the largest scalar budget drift was below 4 × 10⁻¹⁴ and the sampled divergence below 5.1 × 10⁻¹⁴ per second.

Some coarse stratified releases increased computed total energy by up to 0.011%. The scalar budget check does not establish energy stability. Report those runs and retain their errors.

## Physics

A heavy tongue can roll under the lighter layer and carry vorticity away from the gate. The coarse result also includes numerical diffusion.

## Prediction

The difference from the solver is large on four development releases. The gain over the analytical 0.46 speed estimate is small.

## Decision

Keep this separate solver as a research reference and check the grid and wall effects before interpreting the small differences.

## Limitations

These errors concern laboratory reconstructions. Uncertain gate kinematics, two-dimensional flow and the simplifying density approximation limit transfer.

The Dutch figures and the Rome and Taiwan tables were read before specifying this experiment. No laboratory value is a modern Bay station. Fixed idealized conditions, two spatial dimensions and no field coefficients fitted. Validate transfer in an independent facility before relying on a result.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-overturn-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-overturn-20261229.json)
