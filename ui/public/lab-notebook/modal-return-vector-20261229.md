# Does sideways flow help forecast a turn in the Suisun Bay channels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-vector-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using the sideways part of the tide cut 14-day speed error by 3.56% at the three inland stations. It also raised 18 extra false alarms for currents moving in opposite directions.

## Question

Past USGS evaluations used sideways speed only for quality screening. Can the same signed current rotation used on NOAA profiles improve an inland prediction?

## Method

Restore the measured transverse velocity on the exact bins selected in each forecast history. Compare the two-component turning term, tidal interaction determinant and orbital acceleration alternatives to the earlier independent-axis joint tidal fit, unweighted fit, seven frequencies and holding. Evaluate the actual horizontal vector as well as its axial projection. Verify rotation of the whole input frame at 37 degrees and reversal of the transverse sign.

## Measured

Reproduce prior along-channel joint velocity scores and counts. Use common finite profiles. Require lower mean two-layer axial RMS and vector RMS than the joint fit overall, per site, in the first five days and on day 14. Require no individual 14-day axial regression over 5%, lower error than holding everywhere the last scheduled observation exists, no loss of signed hits or increase in false calls at 2 cm/s, and no worse flood or ebb timing with unmatched turns charged 90 minutes. Record sensitivity at 1 and 4 cm/s, daily and per launch. Keep skill separate from heading and sensor placement.

## Results

The earlier controls reproduced. Across 34,946 valid profiles on 27 launches, the interaction of the daily and twice-daily tide reduced average axial RMS error from 9.776 to 9.428 cm/s. The horizontal vector error fell from 10.354 to 9.997 cm/s. There were 22 wins. The largest loss was 3.14%.

Axial error fell from 9.225 to 8.671 cm/s on 26 usable first-five-day windows and from 10.231 to 10.005 on day 14. On all 26 launches with a final reading, the interaction forecast beat holding it unchanged. The matched errors were 9.480 and 72.191 cm/s.

At 2 cm/s the interaction found 362 of 1,199 oppositions against 318 for the previous fit. False calls rose from 402 to 420. Flood and ebb penalties fell from 16.200 and 14.251 to 15.762 and 14.241 minutes.

The spin, acceleration and combined orbital-rate alternatives reached 9.538, 9.489 and 9.437 cm/s with 430, 428 and 449 false calls respectively.

## Physics

The way daily and twice-daily motion turn relative to one another carries information about the velocity along the channel. The comparison uses both signed velocity components from each instrument.

## Prediction

The decrease in speed error is consistent enough for a follow-up. The increase in false alarms fails the stated warning condition.

## Decision

Keep the interaction as a research candidate. Test the shared motion separately from the velocity difference between depths.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-vector-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-vector-20261229.json)
