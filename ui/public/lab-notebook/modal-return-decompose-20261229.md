# Is the gain at the inland stations coming from the mean tide or the vertical shear?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-decompose-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Combining the new depth mean with the earlier shear improved both warning counts overall. Toland Landing still lost on both measures.

## Question

The interaction forecast gained 44 signed detections at the expense of 18 additional false alarms. Can we isolate the cause?

## Method

Retain the full two-component mean from the interaction of the two daily bands. Substitute the shear from the older joint regression, the signed turning term or the orbital acceleration fit. Also pair the interaction shear with the older mean. Include an equal mean over the four shear forecasts, and a conservative alternative retaining the weakest shear along the interaction shear vector if every model agrees on its direction. Compare signed detections, timing and speed against both unmixed fits.

## Measured

Reproduce prior along-channel joint velocity scores and counts. Use common finite profiles. Require lower mean two-layer axial RMS and vector RMS than the joint fit overall, per site, in the first five days and on day 14. Require no individual 14-day axial regression over 5%, lower error than holding everywhere the last scheduled observation exists, no loss of signed hits or increase in false calls at 2 cm/s, and no worse flood or ebb timing with unmatched turns charged 90 minutes. Record sensitivity at 1 and 4 cm/s, daily and per launch. Keep skill separate from heading and sensor placement. Require no added adverse effect at TOL, where opposition is rare. Keep the predicted mean exactly fixed for shear substitutions.

## Results

At 27 inland starts the combined estimate lowered average axial error from 9.776 to 9.469 cm/s. It won 21 times, with no loss above 5%. The flood and ebb penalties were 15.706 and 14.033 minutes.

It found 338 oppositions with 400 false calls against 318 and 402 for the older fit. At TOL it fell from ten to eight correct and rose from 45 to 47 false calls. The full interaction had 362 correct and 420 false across all sites.

Averaging four shear estimates gave 9.421 cm/s with 345 correct and 408 false calls. Using the weakest consistent shear gave 9.465 cm/s with 311 correct and 344 false calls.

## Physics

Retaining most of the speed gain while replacing the vertical difference points to a change in the common tide. Warning counts also depend on shear near the crossing.

## Prediction

The combined forecast missed its local requirement at the station with the fewest opposing observations. The conservative alternative gave up true detections.

## Decision

Keep the mean and shear diagnostics. Do not switch the forecast mixture.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-decompose-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-decompose-20261229.json)
