# Does the physical dock need a vertically stratified storage model rather than a long reach?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-shelter-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Two pools can match much of the observed delay. Adding more compartments improves the surface current but removes the salt swing at the back.

## Question

A tidal basin may mix across its width but retain dense water at the bottom over several oscillations.

## Method

Represent the basin as two equal moving volumes with countercurrent transfer determined by the available density difference, open hydraulic control and vertical return set by continuity. Compare to a fully mixed basin, to its zero-density limit, and to finite travel through a short chain of pools. Use published entrance dimensions and prescribed stage. Preserve total mass and water direction and evaluate stratification, phase, gross transport and the downstream salt signal. No separate local damping adjustment.

## Measured

Require water and salt closure, nonnegative concentrations and timestep stability. Any change must improve multiple independent measures and hold up at finer resolution before recommendation. No coefficient fit on these tests. Preserve failed cases.

## Results

With open-dock river histories and the two-layer hydraulic limit, one pool averages 0.68 ppt RMS error at the back and a 298 second lag. Two pools give 0.66 ppt and 449 seconds, near the roughly 481 seconds in the two observation traces. Their amplitude ratio is only 0.20 compared with roughly 0.49 measured.

With four, eight and sixteen pools the rear salt error grows to 0.80, 1.01 and 1.21 ppt. The latest lag is 1,333 seconds and the amplitude ratio falls to 0.033. Despite that failure the last model improves the surface flux error to 0.63 L/s. Net flow cannot resolve the internal salt distribution.

The maximum fraction exported in a step is below 0.07. Halving the time step changes salinity errors by under 0.001 ppt. Total integrated salt residual is below 4e-14 in calculation units. Some narrow passive chains remain unsettled after 60 periods.

## Physics

Solving two layers preserves opposing flow. Repeatedly mixing independent compartments introduces a length scale with no direct analogue in the basin.

## Prediction

A single successful delay at two compartments is sensitive to spatial resolution and fails the measured amplitude check.

## Decision

Reject this chain as a predictive rule. Retain as a conservation and resolution test.

## Limitations

A distorted physical model with an idealized footprint. The water balance infers lower-layer transport from level and particle imaging. River sensor placement changed. The two boundary curves per configuration share one surface discharge reference. This exercise cannot grade an operational Bay forecast.

Development experiment motivated by known laboratory failures. Table 7.4 bottom volume is inferred, point measurements cannot determine cross-section transport. Do not apply the dock scale or the distortion factors to Bay forecasts.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-shelter-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-shelter-20261229.json)
