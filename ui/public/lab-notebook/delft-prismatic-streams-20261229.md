# What if vertical transport is mostly a hydraulic counterflow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-streams-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Changing the hydraulic shear distribution alone did not recreate the measured salt limit.

## Question

Opposing flows can exchange volume while net advection is small. A scalar diffusivity can reverse this transfer or overrun a gentle salt front.

## Method

Integrate a two-stream finite-volume model with upward continuity and an equal-depth constraint. Drive the shear from the signed bulk current and vertically integrated buoyancy head. Test a zero-shear blank, fixed vertical friction, reversed stagger, analytical stress profiles, tide cycle closure, zero salinity contrast in momentum, and actual versus prototype scales. Check conservation of each tracer and exchange at the seaward section including its return flow.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

In two streams at 500 m the ordinary scaled maximum error was 13.70 km. Reversing the inherited velocity shear reduced it to 12.06 but worsened tidal swing from 2.17 to 2.81 km.

The two-layer oscillating approximation reached 12.79 km maximum error. The extra fluxes cancel in the imposed depth mean.

## Physics

Reversing the shear is a diagnostic. The tank measurements do not justify imposing a permanent reversed profile.

## Prediction

Several different incorrect profiles reduce one error while increasing another.

## Decision

Do not choose a velocity direction from a single fit statistic.

## Limitations

Laboratory and idealized field reconstructions, not forecast leads. All reported reach distances use full-scale units. Initial screening includes results at the cycle limit and identifies the separate settled counts.

The 35-case Delft data have been seen. These are alternative hypotheses after the first transport screen. Freeze the same inputs across all arms. The field appendix remains withheld from fitting and evaluation until a transfer protocol is settled. Preserve all negative results.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-streams-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-streams-20261229.json)
