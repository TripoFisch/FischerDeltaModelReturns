# Do the flume’s distorted dimensions change the diagnosis?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-distortion-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Accounting for the distorted flume reduced the error without closing the gap.

## Question

Horizontal distances scale ten times faster than depth. The primary prototype calculation missed most of the salt retained in deep tests.

## Method

Re-derive both eddy coefficients in actual tank coordinates. Solve the same reference dispersion in both coordinates, preserving gravity, nominal roughness, concentration and tidal volume. A simultaneously scaled vertical diffusivity has dimensions of depth squared over period. The longitudinal one scales as distance squared over period. Compare absolute and relative transport errors and evaluate zero-gradient, zero-buoyancy and amplitude limits.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

For eight layers at 500 m, using the tank vertical diffusivity scale reduced the maximum error from 14.82 to 13.50 km and minimum error from 16.35 to 14.19. Mean absolute error in the tidal swing fell from 2.71 to 1.90 km.

The dimensionally similar longitudinal and vertical diffusivity ratios are 5,120 and 51.2 respectively. The unscaled prototype equation gives a different mixing time.

## Physics

The scale conversion is a laboratory requirement. Applying the tank roughness multiplier to a full-scale field calculation would be unjustified.

## Prediction

The matched limits remain poor even after scaling. The dimensional comparison holds bulk flow fixed and is not a separate measured tank-velocity validation.

## Decision

Keep the tank and field scalings distinct.

## Limitations

Laboratory and idealized field reconstructions, not forecast leads. All reported reach distances use full-scale units. Initial screening includes results at the cycle limit and identifies the separate settled counts.

The 35-case Delft data have been seen. These are alternative hypotheses after the first transport screen. Freeze the same inputs across all arms. The field appendix remains withheld from fitting and evaluation until a transfer protocol is settled. Preserve all negative results.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-distortion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-distortion-20261229.json)
