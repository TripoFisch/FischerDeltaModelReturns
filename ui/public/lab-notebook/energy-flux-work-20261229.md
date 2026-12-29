# How much can the wake respond to unresolved lateral mixing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-work-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Returning all donor mixing losses reduced fast-wake error to 2.88 mm/s with a common carrier, but found only 1,017 of 9,138 correct opposing currents.

## Question

Can energy lost during horizontal transport explain missing shear reversals?

## Method

Bound the effect by returning all kinetic energy lost to conservative donor mixing to the unresolved store before stress and dissipation. For each water cell subtract the kinetic energy of its mixed velocity from the energy transported by the same donor fluxes. Reject a negative difference outside roundoff, distribute the difference to adjacent energy interfaces as in the volume treatment. Include this extra production separately in the ledger. Compare the depth-resolved and common carrier. This deliberately optimistic bound includes numerical mixing. It cannot establish real turbulence production.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls and the fixed-position molecular-memory case in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets, verify a discrete stored energy ledger below 1e−10 m²/s² with nonnegative transfers from shear to unresolved energy to dissipation. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events. Require a nonnegative transported store, disturbance-free uniform energy to within 1e−10, closed boundary-adjusted energy balance below 1e−10 m²/s² per layer and a total outflow step fraction ≤0.8, allowing round-off. Compare four and eight substeps, including open flux and drift. Any isolated gain remains developmental.

## Results

In the faster wake, energy supplied by donor mixing was 0.00218 m²/s² per layer with the common carrier. This was greater than the 0.00170 from vertical shear. The near error fell from 2.916 to 2.882 mm/s. Correct detections fell from 1,401 to 1,017 and false ones from 7,617 to 4,142.

With the fully varying carrier the faster near error fell from 3.249 to 3.065 mm/s and the higher-quality subset from 2.770 to 2.612. Correct detections fell from 2,248 to 1,787, an additional 461 missed observations.

In the slower near wake the fully varying carrier worsened from 0.603 to 0.606 mm/s. The common carrier worsened from 0.634 to 0.635. The initial synthetic axis test required a more accurate expression for donor variance before the measured runs.

## Physics

The donor bound assigns energy lost by numerical averaging to mixing. This can deliver more energy than vertical shear and damp genuine reversing motions. It is an upper bound on this numerical contribution.

## Prediction

The lowest faster-run RMS among these alternatives is a poor indicator of whether a return flow survives. The threshold and slow-run checks failed.

## Decision

Reject recycling the whole donor loss. Next separate transport error from physical mixing with a less diffusive conservative flux.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-work-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-work-20261229.json)
