# Does the existing channel transport physics reproduce the Dutch flume?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-salt-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Applying the existing steady channel dispersion law to the oscillating tank misses the maximum reach by 19.08 km on average.

## Question

A long uniform tidal flume exposes mistakes in transport without bathymetric uncertainty.

## Method

Run the native channel law where applicable, or its exact transparent equivalent, on a periodic flow with an open sea boundary and fixed upstream freshwater. Audit geometric continuity, nonnegative inventory, grid and spin-up. Predict both salt limits for all eligible settings with one unchanged configuration. Treat unspecified ocean boundary, scaled roughness and threshold uncertainty as separate sensitivity cases.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

On the 250 m mesh the corresponding minimum-reach error is 20.67 km. Pure advection gives 17.03 and 17.25 km. Correcting the steady formula for distortion gives 15.55 and 17.15 km.

All 35 settings settle at the three spacings with finite, bounded concentration. Mean maximum error from the steady formula remains between 19.08 and 19.11 km. Refining the mesh cannot account for that discrepancy.

The oscillation passes through zero bulk flow. Salt can still move when the mean flow is small. The experiments measure a saline front at a specified threshold, not the distance travelled by a single particle.

## Physics

An instantaneous width-based estimate leaves out the duration of the tide and the time needed to mix across the channel.

## Prediction

The steady approximation loses to even the pure advection reference on the pooled reach diagnostics. This does not establish its value in a straight river under persistent discharge.

## Decision

Reject this unqualified substitution on a reversing tank. Keep the native law as an explicit control.

## Limitations

The Delft report tabulates scale-model salt reach in prototype units. Only 32 of 35 distinct settings have a measured minimum. This is an idealized reconstruction. A carrier-flow check is separate from a laboratory salt score.

Delft appendix located before registration. Do not use measured salt limits to choose physical parameters. A sensitivity test on a known flume is a development experiment. Preserve untouched field and operational records.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-salt-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-salt-20261229.json)
