# Which part of the prior tide matters to stress, speed or direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-direction-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Remembering speed while using the present direction improved average error at all eight Bay sites. The gain was less than a tenth of a millimetre per second.

## Question

Does carrying a vector from before the turn mislead us when the speed persists but the direction changes?

## Method

Keep the two-day initialization and same relaxation time. One alternative carries speed only, multiplies it by current velocity and subtracts instantaneous quadratic drag. A second carries velocity only and multiplies the difference by instantaneous speed. Fit each separate two-component design to earlier shear errors and keep the depth mean fixed. Test both whether or not full delayed drag helps.

## Measured

Evaluate separately inside and outside San Francisco Bay. Compare equal-weight launch averages and individual losses. Require lower axial and vector RMS for the 14 days, days 1–5 and day 14 and no individual fortnight axial loss above 5%. Check omission of each survey campaign and retain hold only for valid final readings. Require flood and ebb timing with unmatched turns charged 90 minutes to be no worse and 2 cm/s signed hits at least as high with no additional false calls. Retain 1 and 4 cm/s. Preserve results even if the duration, event or instrument criteria fail. No production change. Compare against the interaction control and report the original delayed-vector result. Apply the same shear, symmetry, constant and mean conditions.

## Results

With recent speed the Bay error fell from 5.8425 to 5.8356 cm/s. Shear error fell from 1.8682 to 1.8489. Hits rose from 199 to 202, false calls from 113 to 114. The ebb penalty fell from 12.03 to 11.57 minutes, the flood penalty rose from 12.54 to 12.56.

Remembering the velocity direction through a lagged velocity vector gave 5.8375 cm/s with seven Bay wins. It found 194 oppositions with 110 false calls and increased the ebb penalty to 12.37 minutes.

Outside the Bay the speed and velocity alternatives gave 14.024 and 14.028 cm/s with only three and four wins in six. Both lost correct detections and raised first-five-day error compared with the interaction by itself.

## Physics

The water can retain mixing from the earlier current even when its direction has changed. The scalar delay lets the stress direction follow the present velocity.

## Prediction

The Bay gain is small and directionally consistent on this sample. There is no evidence here that the point measurement can resolve an effect that small in isolation.

## Decision

Keep the speed memory for a broader research test. Neither version qualifies for operational use.

## Limitations

Use the NOAA CO-OPS historical current survey catalogue already archived by projected-tide. Exclude all stations used in the 39-deployment comparison and every station with earlier profiles in current-transfer, projected-tide, turn-transfer and paired-survey. Select in ascending ID order. Check up to eight sufficiently long deployments each for SFB12, SFB13, PUG17, CLR22, CAB14 and NYH19, seeking four eligible per Bay campaign and two per other campaign. Apply the 43-day catalogue, 42-day data, six-minute cadence, upward-looking direction, flood-axis and 6–60 quality-bin tests in paired-survey. Use only the 28-day history before each launch and known tidal clocks. Require 80% of both the first 21 and the final seven training days for each view, and 80% of the verification period. Skip unsupported cases. Freeze predictions for all 20,160 future minutes and copy the seal digest off the compute host before requesting the two target weeks. Use the actual minute of each observation. Preserve gaps, exclusions and revised archival status. Survey dates can overlap earlier campaigns. These are new instrument locations within this comparison and retrospective launches. Operational receipt delays are unknown. No measured velocity result establishes flow across the entire channel, fishing success, a salinity forecast or a head-to-head with DSM2. Leave earlier USGS and laboratory reservations closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-direction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-direction-20261229.json)
