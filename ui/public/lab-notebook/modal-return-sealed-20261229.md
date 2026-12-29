# Does the fixed rim do pressure work on the observed wake?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-sealed-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The apparent pressure imbalance came from work at the imposed edge. A second boundary that removed the edge shear also failed before laboratory replay.

## Question

The constant-flux edge failed the projection energy check before replay. Is this failure a sign mistake or energy exchange at the edge?

## Method

Repeat the synthetic fixed-flow check with a separate prescribed-edge work term. For outward anomalous speed divided by grid spacing u and pressure variable phi, add phi times u on every prescribed open face to the orthogonality residual. Keep the failed gain values visible. Reject any previously failed case for measured trials even if the new budget balances. As a new alternative impose zero depth-varying face anomaly on the open rim before the solve. The depth-mean transport can still enter and leave. Compare this alternative against free adjustment at both one and two modes.

## Measured

At the primary 5% cutoff require fewer or equal false calls and at least as many signed hits as the common and full controls for both speed regimes in both zones. Also require lower lower-layer anomaly RMS, including the high image-weight subset, and no increase in penalized turn errors in either direction. Retain 2% and 10% for sensitivity. Require a stable change between four and eight substeps, no larger than the full carrier's RMS change. Reject any recorded normalized mass, momentum, vertical-boundary, top or net transport energy defect exceeding 1e−10, mean defect above 1e−12 m/s or accepted stage crossing fraction above 0.8 plus roundoff. Confirm stationary input, axis swap within 1e−12 m/s and the original donor controls. These are measured-mean reconstructions. No operational change. Require true modal pressure residual below 1e−9 per second, projection energy orthogonality error below 1e−10 and no gain in the grid sum of squared face speed including the implied vertical component. Test at both run speeds. Keep the same eight and four substep comparison and also compare to the matching unprojected cosine carrier. The prescribed anomaly energy test is synthetic only. For that test require the corrected identity to close but preserve the original rejection if uncorrected energy rose.

## Results

Allowing for prescribed pressure work reduced the one-mode orthogonality error from about 1.065 × 10⁻⁶ to 3.19 × 10⁻¹⁹. The two-mode error fell from 7.36 × 10⁻⁷ to 1.34 × 10⁻¹⁹.

The projected gains of 1.10 × 10⁻⁶ and 7.66 × 10⁻⁷ remained. Imposing zero shear on the rim then changed a steady profile by 0.001999 and 0.003447 m/s against the 10⁻¹² m/s test.

## Physics

Enforcing an incoming flow can supply energy. Erasing its shear where it enters creates an artificial gradient even in a uniform current.

## Prediction

These are synthetic controls. Neither failed case received a physical score.

## Decision

Retain the work term for prescribed boundaries. Reject the zero-shear rim and exclude both variants from the observed comparison.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-sealed-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-sealed-20261229.json)
