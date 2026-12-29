# Is weaker mixing at a viscous wall important for the slower wake?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-damping-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Damping mixing at the wall preserved more of the slower wake. In the faster wake, changing the wall distance changed which reversals survived.

## Question

An undamped mixing length might erase vertical shear where bed friction is weak.

## Method

Multiply the mixing length by one minus the exponential of negative wall distance in viscous units divided by 26. Use the bed shear proxy from the first modeled level, before vertical diffusion, to define friction velocity. Use the same dimensionless constants in both laboratory regimes. Also test a symmetric wall distance with the nearest boundary replacing the height factor. These are hypotheses, not fitted tank values.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines.

## Results

With damping in the slower run, the loss in correct near-island detections dropped from 465 to 58 relative to full transport. The two timing penalties fell from 0.984 and 0.661 to 0.973 and 0.652 seconds.

In the faster near field, the damped case recovered 3,257 correct detections with 22,438 false calls. The nearer-boundary length reduced the error from 3.763 to 3.267 mm/s and false calls to 15,081. It found just 2,122 correct detections.

Neither control of mixing cut the fast near-field timing errors to the common-speed result of 5.39 and 3.92 seconds. The nearer-boundary estimate gave 6.37 and 4.56 seconds.

## Physics

Using the nearer boundary as the length scale allows stronger mixing than the product law in mid-depth. The vertical distribution of stress matters even at unchanged molecular bed traction.

## Prediction

No single damping rule carried the gains through both speeds and both turn directions.

## Decision

Reject both replacements. Look for independent constraints on how shear production and mixing change during a turn.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-damping-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-damping-20261229.json)
