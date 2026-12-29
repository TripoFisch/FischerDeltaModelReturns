# Should a pressure step count half a cell on the edge of a camera?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-half-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Counting half a cell at the camera boundary reduced the fast near error a little. It still predicted thousands of extra reversals.

## Question

Imposing a uniform vertical inflow was inconsistent with the uniform measured profile in the synthetic test. Does using half the volume on an open face change the projected solution?

## Method

Retain the zero-anomaly boundary only as a failed constant-flow test and report its defect. For a free exterior correction the face on the rim has only one adjacent interior cell. Count that face with half the interior volume in the pressure norm, double its contribution to the boundary diagonal, and compare with the earlier equal weights in the same one- and two-mode solves. Carry only laws passing the original synthetic checks into the laboratory replay.

## Measured

At the primary 5% cutoff require fewer or equal false calls and at least as many signed hits as the common and full controls for both speed regimes in both zones. Also require lower lower-layer anomaly RMS, including the high image-weight subset, and no increase in penalized turn errors in either direction. Retain 2% and 10% for sensitivity. Require a stable change between four and eight substeps, no larger than the full carrier's RMS change. Reject any recorded normalized mass, momentum, vertical-boundary, top or net transport energy defect exceeding 1e−10, mean defect above 1e−12 m/s or accepted stage crossing fraction above 0.8 plus roundoff. Confirm stationary input, axis swap within 1e−12 m/s and the original donor controls. These are measured-mean reconstructions. No operational change. Require true modal pressure residual below 1e−9 per second, projection energy orthogonality error below 1e−10 and no gain in the grid sum of squared face speed including the implied vertical component. Test at both run speeds. Keep the same eight and four substep comparison and also compare to the matching unprojected cosine carrier. Apply the kinetic-energy test to the corresponding face volumes for each pressure projection.

## Results

The half-weight two-mode fast case reached 4.2102 mm/s against 4.2555 at full weight and 4.0968 without projection. High image-weight error was 3.516 mm/s. Correct calls fell to 4,604 and false calls to 27,933. The turn penalties were 7.62 and 5.39 seconds.

The step disagreement was 0.7116 mm/s. With one mode the near error was 4.5894 mm/s, with 4,906 detections and 34,234 false calls.

The slower two-mode run gave 0.6427 mm/s, 4,369 detections and 2,922 false calls. The corresponding unprojected values were 0.6365, 4,368 and 2,709.

## Physics

The projected correction depends on the distance to the assumed exterior pressure. Both ways of placing the boundary admit an adjustable velocity.

## Prediction

The change of edge weight left the near-wake error above the simpler transport and failed the false-call test at both speeds.

## Decision

Reject half weighting as a remedy. The flow outside the measurement area remains unknown.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-half-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-half-20261229.json)
