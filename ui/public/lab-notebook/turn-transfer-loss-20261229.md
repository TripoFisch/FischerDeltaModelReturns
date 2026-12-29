# Does dissipating small eddies by molecular diffusion restore suppressed reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-loss-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Adding molecular loss recovered some reversals. A longer effective mixing length gave a low error in the fast wake but detected only 370 of 9,138 opposing samples.

## Question

A weak wake may not develop a long-lived turbulent cascade.

## Method

Add molecular energy decay at viscosity divided by mixing length squared both in the predictor and energy step. Compare with using the nearest boundary instead of the product length. Leave both lengths undamped at finite wall distance. Use exactly the same two coefficients and distances in both runs.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets, verify a discrete stored energy ledger below 1e−10 m²/s² with nonnegative transfers from shear to unresolved energy to dissipation. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events.

## Results

With the product length, adding molecular dissipation raised correct near-island detections from 3,799 to 3,852 in the slow run and from 1,946 to 2,297 in the fast one. Error rose from 0.565 to 0.603 and 3.112 to 3.227 mm/s.

In the fast case, the nearest-boundary length gave 2.989 mm/s with 9,946 false calls and 370 correct. In the slower case it made 2,811 correct and 1,273 false calls. Neither was as sensitive to direction changes as the earlier full transport.

In the fast case the two directional penalties for the nearest-boundary rule were 5.66 and 4.40 seconds. The simpler molecular common carrier had 5.39 and 3.92.

## Physics

The charging and decay rates change together with the assumed size of the eddy. A calculation that removes shear too aggressively can lower squared error by missing short reversals.

## Prediction

Neither rule met the timing and detection requirements.

## Decision

Reject choosing the length from mean error. Track the opposing samples and false calls independently.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-loss-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turn-transfer-loss-20261229.json)
