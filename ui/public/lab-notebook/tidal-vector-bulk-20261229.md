# Can turbulent shear diffusion work with a simpler three-dimensional transport speed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-bulk-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Common-speed transport with damped mixing was the least sensitive fast-wake option. It still missed real opposing flow.

## Question

The earlier full layer velocities were sensitive to time step, independently of the column stress.

## Method

Compare the same wall-damped closure using two-slab advection or a common velocity through the column, with all 24 vertical levels contributing stress. Test each against the corresponding molecular result as well as full and common controls. Report coarse and refined agreement.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines.

## Results

In the fast case the refined solution differed from the coarse one by 0.008 mm/s RMS for common transport with damping and 0.046 for two moving slabs. Full transport with the same mixing changed by 0.242 mm/s.

Compared with common molecular flow in the fast near field, damping lowered error from 3.452 to 3.218 mm/s and false alarms from 12,417 to 10,647, but correct detections dropped from 2,666 to 2,406. Farther away it missed 4,817 additional signed events.

Two moving slabs with damping recovered 2,915 fast near detections but made 20,428 false alarms. In the slower near field they detected 4,201 against 4,209 for full transport and raised false alarms from 2,582 to 2,824.

## Physics

The transport velocity can be simplified while retaining a separate vertical stress calculation. This controls numerical sensitivity independently of the ability to carry opposing flow.

## Prediction

The smaller step discrepancy did not rescue the reversal test.

## Decision

Keep the simpler transport as a stability reference. Reject as a replacement for the measured wakes or estuary forecasts.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-bulk-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-bulk-20261229.json)
