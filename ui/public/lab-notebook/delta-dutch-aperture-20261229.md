# Can a hydraulic control at a side entrance limit false exchange?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-aperture-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A critical-flow limit removes most of the spurious exchange. The salinity peak still arrives early, and refinement changes the timing.

## Question

With the same vertical shear machinery that helps in a uniform tank, the tidal dock exchanges far too much water, especially at finer spatial resolution.

## Method

Apply an equal-layer composite Froude critical control at the mouth to the shear velocity alone while preserving prescribed total discharge. Use the vertically integrated available density contrast and a more conservative velocity bound based on the net transport. Compare each with the previous unconstrained run, the published mixed-basin calculation and the pure-prism result. Test both signs and zero density contrast and refine x, depth and duration. Report flux and timing in addition to the back-of-dock salt error.

## Measured

Require water and salt closure, nonnegative concentrations and timestep stability. Any change must improve multiple independent measures and hold up at finer resolution before recommendation. No coefficient fit on these tests. Preserve failed cases.

## Results

For two open-dock boundary curves the anomaly limit reduces the mean lower inflow from 2,367 to 950 L. Including the existing tidal velocity gives 924 L. Compare the approximate 912 L from the laboratory balance. Surface RMS error falls from 2.68 to 1.03 and 1.00 L/s. The report’s reference gives 0.89.

The stricter control improves rear salt error from 0.87 to 0.72 ppt. Peak lag changes from 380 to 441 seconds against 481. The same approximation under the two wall boundary records gives 923 L against 1,204 inferred and 433 seconds against 566. It does not represent the wall.

Across all four series, using the stricter limit gives 923, 889 and 857 L at half-, quarter- and eighth-metre cells. The unbounded calculation rises from 2,448 to 4,503. With no density contrast both limits return exactly half the positive storage volume to the lower layer.

## Physics

An energy limit regularizes an increasingly steep pressure gradient at the boundary. Partition into two equal layers is an approximation.

## Prediction

Volume is much closer, yet current and timing remain sensitive to resolution and wall geometry. A depth-mean inlet cannot stand in for a rotating lateral jet.

## Decision

Keep the limited solution as an alternative control and restrict it to laboratory research.

## Limitations

A distorted physical model with an idealized footprint. The water balance infers lower-layer transport from level and particle imaging. River sensor placement changed. The two boundary curves per configuration share one surface discharge reference. This exercise cannot grade an operational Bay forecast.

Development experiment motivated by known laboratory failures. Table 7.4 bottom volume is inferred, point measurements cannot determine cross-section transport. Do not apply the dock scale or the distortion factors to Bay forecasts.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-aperture-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-aperture-20261229.json)
