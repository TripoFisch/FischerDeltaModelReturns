# Do sharper vertical profiles move energy out of the camera view or dissipate it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-work-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Averaging successive velocity estimates dissipated up to 15.5% of the numerical energy loss. The transport budget accounts for that loss.

## Question

Is reduced time sensitivity simply caused by extra damping?

## Method

For each accepted transport step compare the change in kinetic energy with the integrated outward flux of donor kinetic energy. Keep one ledger for donor losses and a second for the convex averaging term of the two-stage operator. Compare each against the direct initial and final energy difference before restoring the measured mean. Keep projection error, pressure and bed impulse ledgers. Report the fraction of two-stage losses introduced by averaging and whether energy losses track successes or misses.

## Measured

At the primary 5% cutoff require fewer or equal false calls and at least as many signed hits as the common and full controls for both speed regimes in both zones. Also require lower lower-layer anomaly RMS, including the high image-weight subset, and no increase in penalized turn errors in either direction. Retain 2% and 10% for sensitivity. Require a stable change between four and eight substeps, no larger than the full carrier's RMS change. Reject any recorded normalized mass, momentum, vertical-boundary, top or net transport energy defect exceeding 1e−10, mean defect above 1e−12 m/s or accepted stage crossing fraction above 0.8 plus roundoff. Confirm stationary input, axis swap within 1e−12 m/s and the original donor controls. These are measured-mean reconstructions. No operational change. Require energy ledger disagreement under 1e−10 m²/s² per step averaged over layers. Do not infer physical turbulent dissipation from a numerical loss.

## Results

At eight substeps, averaging accounted for approximately 8.40%, 8.67% and 10.51% of losses with full, first-mode and common transport in slow water. In fast water the respective shares were 7.91%, 8.00% and 15.47%.

The largest energy accounting mismatch was below 7 × 10⁻²⁰ m²/s² and transport never added net kinetic energy after boundary fluxes. Normalized volume and momentum discrepancies remained below 2 × 10⁻¹⁵ and 3 × 10⁻¹⁸. Top closure was within 1.4 × 10⁻¹².

The imposed mean and the filtered mean agreed with their targets to within 4 × 10⁻¹⁷ m/s. A run needed as many as 9,317 smaller-step retries. The original donor controls were reproduced.

## Physics

The two-stage operator loses energy both when adjacent volumes mix and when the two provisional velocities are averaged. Energy leaving through the image edge is a separate flux.

## Prediction

Balanced transport still gave large frequency errors. The budget isolates numerical damping and cannot quantify real turbulence in the tank.

## Decision

Keep both loss terms and the retry counts in later laboratory comparisons.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-work-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-work-20261229.json)
