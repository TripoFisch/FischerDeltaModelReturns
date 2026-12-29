# Does the current estimate depend on the direction or height of the instrument?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-frame-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The speed gain survived a different channel heading and a narrower set of depths. All three views still gave more false alerts.

## Question

Could a difference in gauge heading or the width of the sampled profile explain the performance of the turning estimate?

## Method

Repeat the complete two-component primary comparison at headings 10 degrees either side. Where at least seven adjacent bins passed the original screen, also remove one at each edge. Keep only times that meet original and alternate masks for both fit and verification, and report the direction of change for each control.

## Measured

Reproduce prior along-channel joint velocity scores and counts. Use common finite profiles. Require lower mean two-layer axial RMS and vector RMS than the joint fit overall, per site, in the first five days and on day 14. Require no individual 14-day axial regression over 5%, lower error than holding everywhere the last scheduled observation exists, no loss of signed hits or increase in false calls at 2 cm/s, and no worse flood or ebb timing with unmatched turns charged 90 minutes. Record sensitivity at 1 and 4 cm/s, daily and per launch. Keep skill separate from heading and sensor placement. Treat these as alternative descriptions of the sampled velocity. They are not estimates of calibration tolerances.

## Results

Rotating by minus ten degrees reduced joint versus interaction error from 9.604 to 9.259 cm/s. The two methods found 310 and 345 opposing profiles with 402 and 413 false calls.

At plus ten degrees the errors were 9.686 and 9.346 cm/s. Correct calls rose from 317 to 358 while false calls rose from 408 to 421.

Dropping the outer bins where supported gave 9.836 and 9.493 cm/s. Correct calls rose from 271 to 296 with 377 and 400 false calls.

## Physics

An instrument samples local velocities. Changing the reference direction changes the current that counts as upstream. Changing the depths changes the measured shear.

## Prediction

The average speed advantage did not depend on a single heading choice. Directional alerts remain sensitive to the observation definition.

## Decision

Preserve the recorded orientation and bin choice. Keep the alternate views in future tests.

## Limitations

A ten-degree perturbation is a sensitivity check. It provides no measurement of actual instrument misalignment.

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-frame-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-frame-20261229.json)
