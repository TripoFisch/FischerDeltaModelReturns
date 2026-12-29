# Can a transverse velocity near zero invalidate a sharp momentum flux?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-limits-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The continuous limit restored axis symmetry. Separate component limits preserved more energy but were least stable under time-step refinement.

## Question

The original shared component bound depended on the sign of a vanishing transverse correction and failed the axis test. Can the limiter be defined continuously?

## Method

Before any tank replay, preserve the synthetic transposition failures. Use a continuous shared coefficient with a common denominator floor equal to the largest component demand from either side. Interpolate between the two-sided minimum and the directional bound in proportion to that component's share of the largest face increment. Separately give the two components their own face factors, retaining one common energy constraint. Test an additional full carrier with component bounds and compare with full shared. Keep the common carrier and individual directional trials on the shared rule only when the original symmetry and budget checks pass.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets. Demand a transport energy gain after accounting for the open boundary below 1e−10 m²/s² per layer in each step. Demand no component overshoot beyond prior face neighbours over 1e−10 m/s. These constraints apply before the pressure step. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events.

## Results

The original sign-dependent limit gave a 0.000994 m/s axis-swap discrepancy. Ignoring corrections below 1e−14 reduced this to 9.78e−11. Continuous scales of one hundredth and one sixth gave 7.59e−12 and 1.063e−12. Each exceeded 1e−12 and was excluded from measured trials. The final methods stayed below 6.29e−14.

Across the laboratory runs the worst component overshoot was 1.74e−16 m/s and no net energy excess appeared. The final energy scale stayed at one. Top closure stayed below 1.32e−12, and the sampled mean and vertical budget errors stayed below 4.46e−17. The previous controls reproduced.

In the fast wake separate component limits avoided 92.7% of donor loss. Near error increased from 4.3185 with the shared limit to 4.4200 mm/s. Refinement changed the result by 2.9703 mm/s. The slower near error went from 0.6512 to 0.6485, still above the original full 0.6461.

## Physics

A vanishing transverse correction can change the permitted axial correction abruptly. Removing this switch fixed the synthetic test. Global energy loss alone did not bound local changes in the fast wake.

## Prediction

Passing a symmetry check is necessary. It did not make these a stable or accurate improvement on the independently measured wake.

## Decision

Keep the numerical safeguards. Reject the component alternative and the fully sharpened shared rule as model replacements.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-limits-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-limits-20261229.json)
