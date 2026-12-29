# Do numerical mixing losses hide the actual return current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-flux-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Removing much of the numerical mixing barely changed near-island speed errors and added false reports of opposing currents.

## Question

Retaining full transport losses as turbulent energy removed too many reversals. What happens if we prevent part of that loss instead?

## Method

Leave viscosity molecular and the measured pressure projection unchanged. At each water step predict the donor result. Propose equal and opposite face corrections towards the centered momentum flux, weighted by one minus the face crossing fraction. Limit them against the old component extrema in each cell and its direct neighbours. Apply one more common factor if the proposed correction would create energy after accounting for boundary work. Use the common carrier first. Report how much numerical energy loss remains and check the original control curves.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets. Demand a transport energy gain after accounting for the open boundary below 1e−10 m²/s² per layer in each step. Demand no component overshoot beyond prior face neighbours over 1e−10 m/s. These constraints apply before the pressure step. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events.

## Results

In the slower wake the correction avoided 86.6% of the numerical kinetic energy loss in the common carrier. The near-zone error fell from 0.6794 to 0.6765 mm/s, but the full-depth control was better at 0.6461. Correct calls rose from 3,635 to 3,684 and false calls from 2,548 to 2,637.

In the faster wake it avoided 78.6% of the loss and reduced near error from 3.4523 to 3.4449 mm/s. The high image-weight subset improved from 3.1779 to 3.1440. Among 9,138 measured cases, correct calls rose from 2,666 to 2,696 while false calls rose from 12,417 to 12,920. Far-zone error rose from 2.1421 to 2.1502.

In the faster near zone one penalized turning error improved from 3.918 to 3.852 seconds and the opposite direction worsened from 5.385 to 5.699 seconds. The change from four to eight steps was 0.0447 mm/s across the recorded area, larger than the small gain in near-zone error.

## Physics

A conservative correction removed most of the energy lost when neighbouring velocities were mixed numerically. That energy did not consistently restore the measured direction.

## Prediction

The sharper transport passes the budgets but misses the required timing, remote-zone and false-call comparisons. The measured mean still drives the calculation.

## Decision

Reject this change to common-speed transport. Retain the energy ledger for future comparisons.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-flux-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-flux-20261229.json)
