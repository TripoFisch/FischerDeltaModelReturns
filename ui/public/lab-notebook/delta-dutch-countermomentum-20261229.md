# Do entrance losses and horizontal momentum transport resolve a false two-way current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-countermomentum-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Advecting horizontal momentum and charging an entrance loss gives a better surface flux than the published box calculation. It undershoots the inferred near-bed volume.

## Question

A vertical column can accelerate forever on a maintained salt step without exporting its own momentum. A real jet carries momentum into a dock.

## Method

Test two alternatives on fixed water. Resolve a kinetic head loss on the mouth face separately in each layer, retaining the bulk-discharge constraint. Independently carry horizontal shear momentum with water between faces, using a zero exterior shear inflow and no upstream flux. Keep unmodeled transverse drag distinct. Test their combination and compare with limited and unlimited runs at multiple mesh spacings and fixed salt forcing.

## Measured

Require water and salt closure, nonnegative concentrations and timestep stability. Any change must improve multiple independent measures and hold up at finer resolution before recommendation. No coefficient fit on these tests. Preserve failed cases.

## Results

Open dock, 0.50 m cells. The head loss alone gives 900 L lower inflow with surface error 0.96 L/s. Carrying horizontal shear alone yields 936 L with 0.92 L/s. Combined they give 715 L and 0.73 L/s against 912 L inferred and 0.89 L/s from the published reference.

With both changes, mean rear salt error drops from 0.87 to 0.61 ppt and lag increases from 380 to 445 seconds against 481. With the two later wall records surface error is 0.68 L/s, rear error 0.45 ppt and lag 446 seconds against 566. Wall-induced changes in transport are still missed.

At the three finer meshes across four curves the combined treatment gives about 729, 704 and 687 L. Surface error stays near 0.70 to 0.72 L/s. Stratification still exceeds 4 ppt in the central span on average. No calculation here predicts lateral shear. The salt and water ledgers close to better than 1e-10 in solver units.

## Physics

Resisting a local pressure step and moving the resulting shear downstream each reduce the excess. Together they may remove the same kinetic head twice. The horizontal term is a simplified velocity equation.

## Prediction

Measured discharge and point salinity both improve, but no version matches all three transport metrics across treatments and sizes.

## Decision

Retain the head and inertia alternatives as separate development cases. Require a straight-channel transfer and independent lower-layer measurements before field use.

## Limitations

A distorted physical model with an idealized footprint. The water balance infers lower-layer transport from level and particle imaging. River sensor placement changed. The two boundary curves per configuration share one surface discharge reference. This exercise cannot grade an operational Bay forecast.

Development experiment motivated by known laboratory failures. Table 7.4 bottom volume is inferred, point measurements cannot determine cross-section transport. Do not apply the dock scale or the distortion factors to Bay forecasts.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-countermomentum-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-countermomentum-20261229.json)
