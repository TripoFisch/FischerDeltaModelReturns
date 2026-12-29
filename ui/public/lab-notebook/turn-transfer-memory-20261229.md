# Does a turbulent wake keep mixing after the tide changes direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-memory-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Retaining the energy of the previous shear improved the slower wake a little. The faster wake still lost more than half its correctly oriented detections.

## Question

Instantaneous shear mixing reduced velocity error but removed correct signs of opposing flow. Does carrying the energy of unresolved motion through a reversal improve that trade-off?

## Method

Preserve each former pressure-constrained column. Add a nonnegative local turbulent energy per interface, initially zero. Use a backward quadratic predictor for the speed from entering shear with half-step production and dissipation in speed units, viscosity equal to this speed times mixing length. Credit only shear work actually removed from the resolved velocity by that viscosity. Retain energy after implicit dissipation with the predicted turnover time. Use the earlier product length and compare against the identical instantaneous rule. This is memory at a fixed location without advecting the unresolved energy.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets, verify a discrete stored energy ledger below 1e−10 m²/s² with nonnegative transfers from shear to unresolved energy to dissipation. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events.

## Results

At eight substeps, slower near-island error fell from 0.569 to 0.565 mm/s compared with the instantaneous mixing rule. Correct detections rose from 3,744 to 3,799 with the same 2,371 false alarms. The full molecular control still found 4,209.

In the faster case the same change raised near-field error from 3.104 to 3.112 mm/s. Correct detections fell from 1,989 to 1,946 of 9,138. At higher image weights the error was almost identical, 2.670 and 2.669 mm/s.

The largest local discrepancy in stored energy was below 1.1e−19 m²/s². The largest difference between cumulative production, retained energy and dissipation was below 5.6e−13 m²/s². Normalized boundary volume and momentum checks passed.

## Physics

A retained energy variable can be driven solely by the simulated shear work and preserve the discrete momentum and energy ledgers. It says little about where that energy originated along the flow path.

## Prediction

Neither timing nor wake detection improved across both speeds. Matching a volume or energy budget is insufficient.

## Decision

Reject fixed-location memory alone. Keep the energy accounting for later transport experiments.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turn-transfer-memory-20261229.json)
