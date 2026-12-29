# How long does a new flow background last?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-memory-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Learning how fast an offset fades limited the worst loss to under 1.6%. Both ways of fitting that decay made the reversal counts worse.

## Question

Can we learn relaxation and vertical response from the measured tide before launch instead of specifying how fast the correction disappears?

## Method

Within the same 28-day tidal fit, end consecutive non-overlapping 25-hour averages at launch. Estimate lag-one persistence of the vector mean error and shear error separately. Use the dot products of consecutive valid blocks divided by the earlier squared norms, bounded in [0,1]. Apply fractional powers to the last valid launch block. Separately estimate the lag matrix connecting both mean and shear with the same scalar coefficients for both horizontal components. Bound the largest singular value at one and use piecewise linear interpolation from one predicted 25-hour block to the next. Preserve gaps. Require at least five valid transitions and full last block support. Otherwise use the unmodified forecast.

## Measured

Reproduce prior along-channel joint velocity scores and counts. Use common finite profiles. Require lower mean two-layer axial RMS and vector RMS than the joint fit overall, per site, in the first five days and on day 14. Require no individual 14-day axial regression over 5%, lower error than holding everywhere the last scheduled observation exists, no loss of signed hits or increase in false calls at 2 cm/s, and no worse flood or ebb timing with unmatched turns charged 90 minutes. Record sensitivity at 1 and 4 cm/s, daily and per launch. Keep skill separate from heading and sensor placement. Use the same gates versus the interaction model. Require decay to be non-expansive, and retain each launch’s coefficients, history checks and losses.

## Results

The separate decay rates reduced average 14-day error from 9.428 to 9.380 cm/s. Eighteen starts improved and the worst loss was 1.40%. Coupling the mean and shear reduced error to 9.400 cm/s with 14 wins and a worst loss of 1.54%.

At 2 cm/s separate rates gave 353 correct and 431 false calls. The coupled rates gave 355 and 429. The interaction alone gave 362 and 420. Both versions still raised 24 false alarms at TOL in December.

No launch lost 5%. The smaller speed benefit came with less exposure to an unrepresentative final tidal day.

## Physics

The bounded lag estimates let earlier offsets fade, allowing the regular tide to regain influence. Decay alone cannot anticipate a new discharge or shear regime.

## Prediction

The improvement covers average velocity. The December comparison and the all-station warning condition failed.

## Decision

Retain the fitted decay as a research control for comparing different coastlines.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-memory-20261229.json)
