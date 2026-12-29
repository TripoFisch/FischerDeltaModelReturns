# Can a second look at the current within each step recover a fast wake?

Registered December 29, 2026 UTC before evaluation.

The faster wake shows a strong dependence on calculation interval. Does updating the flux at the end of the predicted step improve both times and speeds?

Use two conservative donor stages. Recalculate the volume and momentum fluxes from the provisional water column and the linearly varying mean face speed at the end of the substep. Average the initial column with the two-stage result. Shorten and repeat both stages if the second crossing fraction would exceed the same bound. Account for the two half-weight boundary exports, then use the original pressure and bed solve once per outer interval. Compare with a single stage for the full, common and first-mode carriers.

At the primary 5% cutoff require fewer or equal false calls and at least as many signed hits as the common and full controls for both speed regimes in both zones. Also require lower lower-layer anomaly RMS, including the high image-weight subset, and no increase in penalized turn errors in either direction. Retain 2% and 10% for sensitivity. Require a stable change between four and eight substeps, no larger than the full carrier's RMS change. Reject any recorded normalized mass, momentum, vertical-boundary, top or net transport energy defect exceeding 1e−10, mean defect above 1e−12 m/s or accepted stage crossing fraction above 0.8 plus roundoff. Confirm stationary input, axis swap within 1e−12 m/s and the original donor controls. These are measured-mean reconstructions. No operational change.

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.
