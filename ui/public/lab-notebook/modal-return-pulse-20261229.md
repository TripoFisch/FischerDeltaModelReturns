# Can we tell a passing pulse from a persistent background change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-pulse-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Requiring several days of agreement avoided both large Texas losses. It also discarded the December improvement at Toland Landing.

## Question

The last 25 hours helped several winter river launches but caused large errors in two Texas channels. Does the prelaunch direction persist long enough to trust?

## Method

Add only the two-component mean error of the interaction fit. Test the average of the last three 25-hour blocks and the median of the projections of the last seven blocks onto the final error vector. Cap the latter projection at the latest magnitude and shrink to zero if the median points elsewhere. A separate conservative rule keeps only the smallest projection supported by three consecutive blocks. Test a second version of that rule which decays with the lag-one mean persistence from the earlier memory study. Keep the original forecast for missing required blocks. No station thresholds.

## Measured

Keep earlier and later NOAA Bay and non-Bay groups separate from the three USGS stations. Require lower 14-day, first-five-day, and last-day RMS for axial and total horizontal velocity in each group versus the interaction fit. Require no 14-day axial loss above 5% on any launch. Keep the original warning test of no fewer correct calls and no more false calls at 2 cm/s, and both directions of penalized turn time. Also report the Texas pair and the December TOL launch, which motivated these tests. Development only.

## Results

The three-block minimum, its decaying version and the seven-block median all left STX1801 and STX1802 at 18.60 and 19.92 cm/s RMS. All three left TOL at 11.09 cm/s in December. A simple three-block average worsened each of those cases.

Across the 27 inland starts the minimum reduced error from 9.428 to 9.288 cm/s with seven wins and no loss over 5%. It gave 351 correct and 429 false calls versus 362 and 420, and increased the flood penalty from 15.76 to 16.02 minutes. With decay the error was 9.394 cm/s with 354 correct and 421 false calls.

The median reached 9.366 cm/s inland with one loss over 5%. The three-block average reached 9.487 with five such losses. Even the decaying minimum increased later Bay error by 0.0166 cm/s.

## Physics

Sign agreement screens out some passing pulses. It can discard the earliest evidence of a persistent shift for the same reason.

## Prediction

Protecting the two Texas launches did not translate to consistently better timing or velocity. The rules were designed after seeing those cases.

## Decision

Reject automatic use of these filters. A prelaunch indicator of river inflow or storage could help separate the causes.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change. All 39 historical NOAA deployments are already open from the paired survey and predecessor studies. Use their exact archived input records. The 28-day history is the only input beyond the clock. Require the earlier coverage rules. Never open another held record here. No paired DSM2 velocity at the same depths. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-pulse-20261229.json)
