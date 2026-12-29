# Can a second look at the current within each step recover a fast wake?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-stages-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Recomputing the water flux within a step made the fast wake less sensitive to the step length. It left a large excess of false reversals.

## Question

The faster wake shows a strong dependence on calculation interval. Does updating the flux at the end of the predicted step improve both times and speeds?

## Method

Use two conservative donor stages. Recalculate the volume and momentum fluxes from the provisional water column and the linearly varying mean face speed at the end of the substep. Average the initial column with the two-stage result. Shorten and repeat both stages if the second crossing fraction would exceed the same bound. Account for the two half-weight boundary exports, then use the original pressure and bed solve once per outer interval. Compare with a single stage for the full, common and first-mode carriers.

## Measured

At the primary 5% cutoff require fewer or equal false calls and at least as many signed hits as the common and full controls for both speed regimes in both zones. Also require lower lower-layer anomaly RMS, including the high image-weight subset, and no increase in penalized turn errors in either direction. Retain 2% and 10% for sensitivity. Require a stable change between four and eight substeps, no larger than the full carrier's RMS change. Reject any recorded normalized mass, momentum, vertical-boundary, top or net transport energy defect exceeding 1e−10, mean defect above 1e−12 m/s or accepted stage crossing fraction above 0.8 plus roundoff. Confirm stationary input, axis swap within 1e−12 m/s and the original donor controls. These are measured-mean reconstructions. No operational change.

## Results

With full variation in fast water, near RMS error fell from 4.2073 to 4.1783 mm/s, correct detections rose from 4,274 to 4,376 and false calls fell from 24,702 to 24,303. The four versus eight substep disagreement fell from 1.0527 to 0.8904 mm/s.

The slower run changed from 0.6461 to 0.6466 mm/s. Correct calls fell from 4,209 to 4,200 and false calls from 2,582 to 2,558.

In fast water the two-stage version with one vertical pattern found 5,333 events with 34,964 false calls at 4.3378 mm/s. Using the same two stages with common speed gave 2,664 detections, 12,363 false calls and 3.4520 mm/s.

## Physics

A second calculation responds to the provisional vertical circulation. Averaging the resulting states also damps the motion.

## Prediction

The largest numerical improvement occurred when the layer speeds varied. The physical reads still favor different methods on different measures.

## Decision

Reject the second stage as a sufficient correction. Keep its energy accounting for further tests.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-stages-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-stages-20261229.json)
