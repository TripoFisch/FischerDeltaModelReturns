# Can a finite time for the shear current to turn preserve salt through a reversal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-inertia-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Retaining the previous current helped a little before changing the stratification law.

## Question

Applying the full pressure profile at every transport step neglects the momentum inherited from the last part of the tide. A reversal can instantaneously change direction numerically.

## Method

Evolve a prognostic, zero-mean shear profile at each face in addition to the imposed bulk tide. Update with the pressure from the density gradient, vertical diffusion of momentum and a vertically uniform pressure multiplier preserving prescribed transport. Apply boundary stress or no slip and compare with the instantaneous vertical modes. Test no buoyancy and no-slip balance, maximum velocities, bulk mass, timestep, vertical mesh and periodic convergence. Keep horizontal acceleration and geometry approximations explicit.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

With the same scaled fixed viscosity, eight layers at 500 m gave maximum error 13.50 km with instant shear and 13.01 km with finite momentum. At 250 m the corresponding errors were 14.08 and 13.48 km.

With a relaxing stress but no stability feedback at 500 m the finite update gave 12.10 km. The nearly steady momentum variant gave 13.26 km.

## Physics

The pressure-gradient impulse and a zero-mean shear constraint allow flow to outlast a reversal. This cannot explain the larger feedback effect by itself.

## Prediction

Tidal range and maximum penetration still favor different limits.

## Decision

Separate current memory from scalar stability in subsequent tests.

## Limitations

Laboratory and idealized field reconstructions, not forecast leads. All reported reach distances use full-scale units. Initial screening includes results at the cycle limit and identifies the separate settled counts.

Delft appendix located before registration. Do not use measured salt limits to choose physical parameters. A sensitivity test on a known flume is a development experiment. Preserve untouched field and operational records.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-inertia-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-inertia-20261229.json)
