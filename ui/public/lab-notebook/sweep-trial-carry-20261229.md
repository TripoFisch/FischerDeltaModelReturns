# Does a delay in bottom friction reveal a missing current near slack water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-carry-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Delayed drag cut shear error slightly in both groups. It also lost eight correct opposing-current detections in the Bay and nine elsewhere.

## Question

In a turning tide, turbulent stress can reflect the flow that has just passed. Can a delayed quadratic drag term improve the interaction forecast across an inlet?

## Method

Use the predicted two-dimensional mean tide as a continuous forcing, fitted to earlier observations only. Take its speed times velocity each minute and relax this vector toward the instantaneous drag with a time constant of one-sixteenth of 12.4206 hours. Integrate the exponential recurrence from rest for two previous days before the training period. Fit the two delayed-minus-instantaneous components jointly to the prelaunch interaction residual in the vertical half difference. Add opposite corrections at the two depths, preserving the earlier forecast mean. This is a response model for two instrument layers. There is no momentum source or channel feedback. For all the delay trials, use minute-by-minute values of the interaction fit for the entire training period and the lead time. Evaluate the same harmonic fit at the extra earlier times without fitting to earlier observations. Fit a two by two map by ordinary least squares without intercept on valid training profiles only. Include a frame check on a synthetic rotating signal.

## Measured

Evaluate separately inside and outside San Francisco Bay. Compare equal-weight launch averages and individual losses. Require lower axial and vector RMS for the 14 days, days 1–5 and day 14 and no individual fortnight axial loss above 5%. Check omission of each survey campaign and retain hold only for valid final readings. Require flood and ebb timing with unmatched turns charged 90 minutes to be no worse and 2 cm/s signed hits at least as high with no additional false calls. Retain 1 and 4 cm/s. Preserve results even if the duration, event or instrument criteria fail. No production change. Compare against the interaction control. Require lower shear RMS, preserved mean to 1e−12 m/s, stable constant forcing, no gain past maximum forcing and rotation or reflection discrepancies below 1e−10 m/s.

## Results

Bay shear RMS fell from 1.868 to 1.854 cm/s. Average along-channel error fell from 5.8425 to 5.8377 cm/s, with six of eight sites improving. First-five-day error rose slightly from 5.7649 to 5.7657. Correct and false calls changed from 199 and 113 to 191 and 106.

Elsewhere shear RMS fell from 4.823 to 4.811 cm/s. Along-channel error fell from 14.032 to 14.027 cm/s. Four sites improved. Correct and false calls changed from 127 and 126 to 118 and 116. Vector error rose from 16.6328 to 16.6372 cm/s.

The fitted mean was preserved within 4.5 × 10⁻¹⁶ m/s. Constant and rotated or reflected examples passed within 10⁻¹². The reference tide reproduced within 7 × 10⁻¹⁵ m/s.

## Physics

During a turn, a delayed drag vector can still point in the previous direction. The trial changes shear with equal and opposite increments in the measured layers.

## Prediction

The small improvement in average speed and shear did not meet the warning and horizon requirements. A change of this size cannot establish improvement beyond instrument uncertainty.

## Decision

Reject full-vector delay for operations. Compare the speed and direction contributions separately.

## Limitations

Use the NOAA CO-OPS historical current survey catalogue already archived by projected-tide. Exclude all stations used in the 39-deployment comparison and every station with earlier profiles in current-transfer, projected-tide, turn-transfer and paired-survey. Select in ascending ID order. Check up to eight sufficiently long deployments each for SFB12, SFB13, PUG17, CLR22, CAB14 and NYH19, seeking four eligible per Bay campaign and two per other campaign. Apply the 43-day catalogue, 42-day data, six-minute cadence, upward-looking direction, flood-axis and 6–60 quality-bin tests in paired-survey. Use only the 28-day history before each launch and known tidal clocks. Require 80% of both the first 21 and the final seven training days for each view, and 80% of the verification period. Skip unsupported cases. Freeze predictions for all 20,160 future minutes and copy the seal digest off the compute host before requesting the two target weeks. Use the actual minute of each observation. Preserve gaps, exclusions and revised archival status. Survey dates can overlap earlier campaigns. These are new instrument locations within this comparison and retrospective launches. Operational receipt delays are unknown. No measured velocity result establishes flow across the entire channel, fishing success, a salinity forecast or a head-to-head with DSM2. Leave earlier USGS and laboratory reservations closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-carry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-carry-20261229.json)
