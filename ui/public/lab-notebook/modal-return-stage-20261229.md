# Does local water storage explain when a persistent velocity adjustment fails?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-stage-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using the recent water-level change gave the smallest average inland error in the background tests. It still missed more reversals and lost 9% on one launch.

## Question

Can the sign of local water-level change warn against holding an unusual flow error near launch?

## Method

Use the same prelaunch USGS profiles and matched water-surface observations, restricted to the original 27 histories only. Form 25-hour mean water levels and tidal mean velocity residuals. Fit two components of the mean velocity to the time difference between adjacent water-level blocks. Subtract the fitted effect of filling or draining from the last observed velocity offset. Also remove the fitted effect of the absolute height anomaly alone, and test the joint projection onto both stage and change. Use centering and only transitions with both levels present. Require five and the final transition, or leave the current estimate unchanged. Keep the shear forecast fixed.

## Measured

Keep earlier and later NOAA Bay and non-Bay groups separate from the three USGS stations. Require lower 14-day, first-five-day, and last-day RMS for axial and total horizontal velocity in each group versus the interaction fit. Require no 14-day axial loss above 5% on any launch. Keep the original warning test of no fewer correct calls and no more false calls at 2 cm/s, and both directions of penalized turn time. Also report the Texas pair and the December TOL launch, which motivated these tests. Development only. Apply these checks only to the 27 USGS replays. Require reliable rank for the selected regression or use the unchanged forecast. Report activation support and improvement relative to persisting the entire mean. No comparable NOAA water-surface history was selected.

## Results

All 27 histories had adequate water-level support with 22 to 25 valid transitions. Removing the fitted effect of level change reduced 14-day axial error from 9.428 to 9.195 cm/s, compared with 9.207 for the unadjusted offset. Fifteen starts improved and the largest loss was 9.04%.

The first five days reached 8.579 cm/s versus 8.605 for the fixed offset. Day 14 rose to 9.557 from 9.520. TOL in December rose from 9.326 to 9.626. The correction gave 359 detections and 426 false calls against the original 362 and 420.

Using height alone reached 9.310 cm/s with four losses over 5%. Using height and change reached 9.276 with three. No equivalent water-level series was used in the coastal trials.

## Physics

A rising or falling surface can accompany temporary storage. A single instrument cannot separate local storage from an incoming wave or a sustained change in discharge.

## Prediction

The apparent extra gain over a constant mean was about 0.012 cm/s. Both the worst-case requirement and the reversal test failed.

## Decision

Keep water-level change as a diagnostic. Reject this rule as a forecast correction.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-stage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-stage-20261229.json)
