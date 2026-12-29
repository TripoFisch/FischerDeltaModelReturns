# Does mixing weaken near slack water long enough for bottom salt to move inland?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-strain-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Relaxing turbulence improved penetration but did not converge reliably at fine resolution.

## Question

A tidal RMS velocity can keep mixing too strong even while the local current passes through zero. Salinity overturn depends on the competition between the two.

## Method

Test a relaxing friction velocity versus the time-independent RMS closure. Use a local mixing length and a kinetic energy budget driven by measured roughness and flow. Include a half-cycle history limit. Test gradient suppression using an independently published stability function only if the required physical gradients can be resolved. Inspect transport under ebb and flood separately.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

At eight layers and 500 m, a current-dependent relaxation gave maximum error 12.84 km against 13.50 for the earlier fixed calculation. Tidal swing error increased from 1.90 to 2.02 km.

At 125 m and 16 layers only five of 35 reached the cycle tolerance, against 31 for the fixed comparison. At 250 m and eight layers 28 met it.

## Physics

The stress update has a finite relaxation time. It is a proxy and does not integrate a measured turbulent energy budget.

## Prediction

The smaller penetration error does not establish numerical stability.

## Decision

Reject an instantaneous equilibrium profile with this stress memory as a replacement.

## Limitations

Laboratory and idealized field reconstructions, not forecast leads. All reported reach distances use full-scale units. Initial screening includes results at the cycle limit and identifies the separate settled counts.

The 35-case Delft data have been seen. These are alternative hypotheses after the first transport screen. Freeze the same inputs across all arms. The field appendix remains withheld from fitting and evaluation until a transfer protocol is settled. Preserve all negative results.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-strain-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-strain-20261229.json)
