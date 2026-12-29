# Does shear-driven mixing limit false reversals behind the island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-wall-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Shear-dependent mixing cut the average error in both wakes. In the faster experiment, it erased more than half the correct opposing-current detections.

## Question

A three-dimensional return flow obeyed continuity but produced too many false reversals. Can stronger vertical shear at higher speed create its own dissipation?

## Method

In the previous 24-layer balanced face model, use an implicit diffusive stress with a shear-dependent kinematic viscosity. At each interface use molecular viscosity plus squared mixing length times magnitude of the vector vertical gradient entering the diffusion step. Choose length 0.4 times height above bed times one minus fractional height. Keep molecular bed traction and zero stress at the surface. Close the velocity and discrete mechanical energy budgets including pressure work.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines.

## Results

At eight substeps per frame, near-island error in the slower case fell from 0.646 to 0.569 mm/s against full molecular transport. In the fast case it fell from 4.207 to 3.104 mm/s. The high image-weight subset improved from 3.578 to 2.670 mm/s. The change on halving the time step fell from 1.053 to 0.193 mm/s in the faster case.

In the faster near field, detections dropped from 4,274 of 9,138 to 1,989. The simpler common-speed control found 2,666 with 12,417 false calls. The new law made 19,322 false calls. Farther away the calculation detected only 11,939 of 31,257, against 23,753 with a common speed.

Across the variable-stress runs the largest vertical energy residual was below 1e−18 m²/s² and top volume residual below 1.3e−12 per second. The prescribed sampled means were retained within 4e−17 m/s.

## Physics

A dissipative stress removed much of the excess shear and reduced sensitivity to the substep. It removed real opposing motion as well.

## Prediction

Meeting the energy budget did not ensure accurate reversals. The model still uses the measured horizontal mean at each frame.

## Decision

Retain the budget check. Reject undamped mixing as a general wake closure.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-wall-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-wall-20261229.json)
