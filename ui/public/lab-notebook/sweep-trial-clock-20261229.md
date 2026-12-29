# Can an hour of predicted current help rank short reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-clock-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A wider time average gained 112 sustained readings in the complete-count comparison. The earlier two-reading average gained 131. Neither worked across all groups.

## Question

Averaging two forecast margins gained 135 sustained readings but had one unmatched call and lost in a coastal group. Is there a more portable way to include duration?

## Method

Apply a centered triangular average to each predicted signed margin using a 30-minute half-width and normalizing for the available forecast slots at the two ends. Separately use a 30-minute half-width running maximum of the adjacent-pair minimum margin, minus a linear time penalty of one event threshold per 30 minutes. Use no targets to decide the calls. Compare with the earlier joint, margin, adjacent minimum and adjacent average forecasts. Retain scheduled counts per launch. Show a second analysis retaining whole launches only where all methods have the exact reference count, and show every omitted launch.

## Measured

Require exact counts on all available readings, no losses compared with joint and margin on adjacent and all readings in each group and with a campaign omitted. Use 2 cm/s and repeat at 1 and 4. Check the conclusions on complete-count launches. Never replace a missing forecast check using the outcome.

## Results

At 2 cm/s the PUG1503 deployment lost an observed match for the paired average, paired minimum and triangle. Dropping the whole affected deployment left 3,766 calls per method. The joint tide found 1,638 sustained readings, the single-slot margin 1,698, the adjacent minimum 1,758 and the average 1,769. This accounts for the earlier difference in retained observations.

The triangular average found 1,750 sustained readings and the time-penalized maximum found 1,581. Including isolated readings, they reached 1,865 and 1,656 against 1,801 for the joint fit and 1,876 for the single margin.

The triangle lost eight sustained readings in the later external group on the full sample. Some complete-count campaign omissions lost eight for the triangle and 87 for the time-penalized alternative. The time penalty alone concentrated calls near strong peaks.

## Physics

A time average can suppress brief changes and lengthen the apparent period of opposing flow. Counting each instrument reading favors methods that stay active during long periods.

## Prediction

The extra detections from the adjacent average persisted at equal observed counts. Wider smoothing failed across groups and the separate penalized maximum often lost to the reference.

## Decision

Keep the strict count check and reject a general move to the wider filters. Count distinct events before inferring an alert benefit.

## Limitations

Separate follow-up using only the 27 opened USGS starts, the earlier 30 and later nine NOAA coastal starts from modal-return, and the 14 opened sweep-trial stations. Keep the five earlier groups and the two additional groups separate. The original observations, masks, orientation, fitted interaction tide, history and issue cutoffs do not change. Recompute and check scores against the published or sealed controls. No newly held-out instruments or dates here. Exclude all reserved USGS and laboratory cases. Keep the limitations on delivery time and sensor accuracy. Historical fits of velocity at two depths do not establish a change in discharge, salt transport or the operational model. Phase and event tests are follow-ups after the point rankings. Keep the same eligible launch list. Score six-minute instruments and fifteen-minute instruments separately and retain the seven survey groups. These are development comparisons.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-clock-20261229.json)
