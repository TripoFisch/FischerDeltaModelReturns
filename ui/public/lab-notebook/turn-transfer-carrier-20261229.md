# Does turbulence memory work better with a common or two-slab carrier?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-carrier-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A simpler carrier cut the fast near-field error to 2.91 mm/s. It found little more than half the reversals seen by the corresponding molecular calculation.

## Question

Full advection left excessive shear and timing errors in the faster flow.

## Method

Use the shear-energy rule including molecular dissipation with two-slab or common advection, holding the same sampled mean and 24 interfaces including the bed. Compare each also against the corresponding previously published damped closure and inspect step refinement. No fitting.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets, verify a discrete stored energy ledger below 1e−10 m²/s² with nonnegative transfers from shear to unresolved energy to dissipation. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events.

## Results

Fast near-field errors were 3.227 mm/s for the full flow, 2.980 for two slabs and 2.913 for the common flow under the same energy rule. Using only stronger images gave 2.764, 2.638 and 2.691 mm/s. The change on halving the time step fell from 0.258 to 0.043 and 0.007 mm/s.

With common transport, the new rule found 1,440 of 9,138 near-island detections with 7,785 false alarms. The corresponding molecular control had 2,666 with 12,417 false alarms. The previous wall-damped rule had 2,406 with 10,647 false alarms.

Farther away in the same case the new common carrier detected 11,948 of 31,257 versus 23,753 for common molecular transport. In the slow near field the new two-slab rule recovered 3,862 of 5,363, but made 2,628 false calls.

## Physics

Simpler transport controls a numerical sensitivity. It cannot account for movement of turbulent energy between cells when the energy remains stored locally.

## Prediction

The apparent gain in average accuracy includes missed shear events.

## Decision

Do not change the operating closure. Transporting the stored quantity itself remains an open question.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-carrier-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turn-transfer-carrier-20261229.json)
