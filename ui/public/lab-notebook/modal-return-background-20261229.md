# Is the water already moving faster toward the ocean when we start the forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-background-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Retaining the last tidal day’s mean error improved average speed over the next fortnight. One launch lost nearly 9% and opposition warnings suffered.

## Question

December at Toland Landing lost most of its opposing currents. Would the most recent measured background have warned us?

## Method

Retain the interaction estimate. Fit its entire prelaunch history and separate the average error during the last 25 hours into column mean and upper–lower contrast in both directions. Add either the mean alone, shear alone or both for the next 14 days. As a second option decay those errors with a 25-hour e-folding time. Leave the forecast alone if the last 25 hours lack 80% support. Check these additions against the original fitted forecast before inspecting the residuals at the December launch.

## Measured

Reproduce prior along-channel joint velocity scores and counts. Use common finite profiles. Require lower mean two-layer axial RMS and vector RMS than the joint fit overall, per site, in the first five days and on day 14. Require no individual 14-day axial regression over 5%, lower error than holding everywhere the last scheduled observation exists, no loss of signed hits or increase in false calls at 2 cm/s, and no worse flood or ebb timing with unmatched turns charged 90 minutes. Record sensitivity at 1 and 4 cm/s, daily and per launch. Keep skill separate from heading and sensor placement. Compare with the interaction control too. Require a smaller opposition count error at TOL in December and no worse short or long horizon group errors. This is a sensitivity to the launch conditions.

## Results

For the 27 inland launches, axial error fell from 9.428 to 9.207 cm/s. It fell from 8.671 to 8.605 over the first five days and from 10.005 to 9.520 on day 14. Only 15 of 27 starts improved. The largest loss was 8.95%.

At TOL in December the last 25 hours suggested a further 3.20 cm/s toward the ocean. The speed error dropped from 11.09 to 9.33 cm/s. False calls fell from 24 to 22.

Across all starts, detections fell from 362 to 357 and false calls rose from 420 to 425. Retaining only the shear offset gave 9.446 cm/s. Applying both offsets gave 9.226 cm/s but 448 false calls. Letting both decay over 25 hours gave 9.411 cm/s and 424 false calls.

## Physics

The last complete tidal day can capture a longer shift in river flow. A constant offset assumes that the shift persists for another two weeks.

## Prediction

The short observation immediately before issue helped the December speed forecast but left most spurious reversals in place. The largest launch loss exceeded the limit.

## Decision

Reject a permanent correction. Test how long the residual motions persisted before launch.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-background-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-background-20261229.json)
