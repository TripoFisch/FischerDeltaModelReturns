# Does the artificial edge of the camera view drive return flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-edges-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Allowing pressure to change the flow at the edge reduced sensitivity to time step. It added 3,598 false reversals near the island in fast water.

## Question

If pressure changes can adjust flux at the camera edge as well, do the conclusions about the island wake survive?

## Method

As a separate physical boundary condition allow each nonconstant cosine mode to adjust flux through the open faces. Use zero exterior pressure correction at those faces in the graph solve. Keep the water-column mean velocity, vertical closure and inner island constraint. Compare to fixed-edge modal projection for both one and two modes. Report open transport, Reynolds-scale sensitivity and turn penalties.

## Measured

At the primary 5% cutoff require fewer or equal false calls and at least as many signed hits as the common and full controls for both speed regimes in both zones. Also require lower lower-layer anomaly RMS, including the high image-weight subset, and no increase in penalized turn errors in either direction. Retain 2% and 10% for sensitivity. Require a stable change between four and eight substeps, no larger than the full carrier's RMS change. Reject any recorded normalized mass, momentum, vertical-boundary, top or net transport energy defect exceeding 1e−10, mean defect above 1e−12 m/s or accepted stage crossing fraction above 0.8 plus roundoff. Confirm stationary input, axis swap within 1e−12 m/s and the original donor controls. These are measured-mean reconstructions. No operational change. Require true modal pressure residual below 1e−9 per second, projection energy orthogonality error below 1e−10 and no gain in the grid sum of squared face speed including the implied vertical component. Test at both run speeds. Keep the same eight and four substep comparison and also compare to the matching unprojected cosine carrier.

## Results

In the fast run the two-mode near error rose from 4.0968 to 4.2555 mm/s. The far error fell from 2.2213 to 2.1620. Near detections rose from 4,645 to 4,736 and false calls from 25,068 to 28,666. Step disagreement fell from 0.9091 to 0.6792 mm/s.

One mode reduced step disagreement from 0.3789 to 0.1920 mm/s but reached 4.5607 mm/s near error, 5,058 detections and 34,518 false calls. In slower water two modes changed near error from 0.6365 to 0.6416 mm/s, detections from 4,368 to 4,370 and false calls from 2,709 to 2,913.

The open solves used at most 54 iterations, with pressure residual under 2.74 × 10⁻¹² per second and energy orthogonality error below 7.3 × 10⁻²⁰. There was no projection energy gain.

## Physics

Allowing a pressure adjustment on all open faces gives the projection room to redirect the horizontal flow while closing the vertical return.

## Prediction

Both observed speeds lost accuracy near the island. We could compare to the unprojected controls only because the prescribed boundary failed its synthetic check.

## Decision

Reject this pressure boundary for a general wake model. Test how much interior water the edge should represent.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-edges-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-edges-20261229.json)
