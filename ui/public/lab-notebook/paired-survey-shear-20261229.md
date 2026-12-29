# Does a sharper vertical interface help a reversing wake?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-shear-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Sharper horizontal transport helped the faster wake away from the island. It lost more than a thousand near-island detections against the full control.

## Question

Does the limiting direction matter when a bottom current retreats and faster surface water moves the other way?

## Method

Keep the same flux constraints but transport the velocity anomalies and move water vertically to enforce continuity. Compare the original full-depth donor control with corrections on the horizontal faces alone, vertical faces alone and both together. Compare loss as well as velocity. Use a shared limit across the two momentum components at each face. Keep the original no-correction conditions at open edges, bed and surface.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets. Demand a transport energy gain after accounting for the open boundary below 1e−10 m²/s² per layer in each step. Demand no component overshoot beyond prior face neighbours over 1e−10 m/s. These constraints apply before the pressure step. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events.

## Results

In the faster experiment the full-depth control scored 4.2073 mm/s near and 2.3231 far. Horizontal correction reached 3.9207 and 2.0684. The common-speed control still did better near the island at 3.4523. For high image weights, horizontal correction scored 3.2182 near and 2.0102 far.

The faster near-zone correct calls fell from 4,274 for the full control to 3,250 for the horizontal correction. False calls fell from 24,702 to 19,794, still above the 12,417 common-speed result. Both turning penalties increased against the full control. The RMS change under refinement was 1.7342 mm/s.

The vertical correction alone and the two directions together gave faster near errors of 4.3230 and 4.3185 mm/s. Together they avoided 81.9% of donor loss, but changed by 2.2596 mm/s with refinement. In the slower wake the horizontal method improved near error only from 0.6461 to 0.6458 and increased false calls from 2,582 to 3,302.

## Physics

The horizontal carrier changes where vertical shear arrives. Restoring a sharp velocity front by itself does not guarantee that the observed return flow arrives at the right time.

## Prediction

All three alternatives fail a required comparison. The fast case is sensitive to time step even in the original full carrier.

## Decision

Reject all three for transfer. Test the sensitivity of the feedback from the vertical profile to the volume crossing each face.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-shear-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-shear-20261229.json)
