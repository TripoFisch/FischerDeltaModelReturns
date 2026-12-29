# Can a three-dimensional pressure adjustment suppress false island reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-pressure-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Holding the incoming layer speeds fixed failed an energy check before we used any observed wake to test that boundary.

## Question

Balancing horizontal divergence by moving water vertically is only one solution. Can changing horizontal and vertical velocities together produce a better prediction of the returning water?

## Method

Project the one-mode and two-mode face anomalies onto incompressible flow in three dimensions. Start from the same cosine horizontal field and zero vertical velocity. At each water step find the smallest squared change in face speeds that closes continuity, accounting for actual grid spacing and layer thickness. Solve the positive horizontal graph Laplacian plus the vertical difference eigenvalue separately for each mode. Leave the measured depth mean unchanged, close top, bottom and obstacle faces, hold camera-edge flow fixed. Transport original momentum with donor fluxes and the same pressure and bed solve. Compare each law to the corresponding carrier without the extra projection.

## Measured

At the primary 5% cutoff require fewer or equal false calls and at least as many signed hits as the common and full controls for both speed regimes in both zones. Also require lower lower-layer anomaly RMS, including the high image-weight subset, and no increase in penalized turn errors in either direction. Retain 2% and 10% for sensitivity. Require a stable change between four and eight substeps, no larger than the full carrier's RMS change. Reject any recorded normalized mass, momentum, vertical-boundary, top or net transport energy defect exceeding 1e−10, mean defect above 1e−12 m/s or accepted stage crossing fraction above 0.8 plus roundoff. Confirm stationary input, axis swap within 1e−12 m/s and the original donor controls. These are measured-mean reconstructions. No operational change. Require true modal pressure residual below 1e−9 per second, projection energy orthogonality error below 1e−10 and no gain in the grid sum of squared face speed including the implied vertical component. Test at both run speeds. Keep the same eight and four substep comparison and also compare to the matching unprojected cosine carrier.

## Results

With one vertical mode the synthetic projection gave a 1.065 × 10⁻⁶ orthogonality error and a 1.102 × 10⁻⁶ gain in squared face speed. Two modes gave 7.36 × 10⁻⁷ and 7.66 × 10⁻⁷ respectively.

Both errors exceeded the 10⁻¹⁰ tolerance. Adding the vertical kinetic energy of the return path did not restore the expected balance.

## Physics

A projection onto velocities with prescribed motion through the rim can receive work from that boundary. The closed energy test assumes no such supply.

## Prediction

No measured score exists for the prescribed rim. Carrying the failed case into the tank tests would confound the boundary and the pressure correction.

## Decision

Exclude this boundary and account for its pressure work independently. Test an adjustable edge.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-pressure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-pressure-20261229.json)
