# Can a short record capture the fortnight after a change in lunar forcing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-lunar-20261229.html) · Observed tidal shear and flow reversals · 2026-12-29 · completed

Adding N2 and Q1 reduced pooled fourteen-day layer velocity error from 0.2142 to 0.1858 m/s on four previously unseen site periods. One station period passed every timing requirement.

## Question

Do additional lunar frequencies and nonlinear shallow-water terms improve a fourteen-day current forecast without losing reversals?

## Method

The simpler independent-layer harmonics lowered velocity error but missed extra reversals. Freeze the original five frequencies, their common-depth and independent-layer versions, as references. Reconstruct their errors on each earlier supported record. Score all alternatives on the same second-fortnight pairs using only the preceding fourteen days of measured velocities as inputs.

The primary candidate adds the elliptic lunar constituents N2 and Q1 to the independent layers. Also test N2 alone, the primary frequencies plus the nonlinear MN4 and MS4 shallow terms, and a regularized version shrinking only the four added frequencies. Use published constituent rates and no externally derived constituent amplitudes or phases.

For a separate nonlinear alternative drive the shear with a prediction of the common tide, training a short speed-dependent memory from the first fortnight only. Use the same frequencies as the primary candidate. Preserve the predicted column mean. Compare with the primary harmonic mean repeated in both layers to separate astronomical and vertical gains.

Check timing on jointly matched layer reversals, by flood and ebb. Record truth turns, lost turns, eligible hits and opposed currents. Include an independent per-layer crossing count unconstrained by pairs, 14 daily velocity errors, common support against lunar recurrence and the last observations, timing penalties at ninety minutes per lost turn and sensitivity to observation gaps. Verify that changing the target data cannot change predictions.

## Measured

Use all earlier sites as development. Evaluate June and September 2022 at CM24 and CM31 only once with the same methods. Require at least 80% support per fortnight, twelve paired reversals in each direction, lower velocity RMS and smaller matched time error for each direction than the previous independent-layer forecast, and no additional lost turn in either direction on every supported new record. Report missing support and tradeoffs against the common tide reference too. Only N2 plus Q1 is the primary challenge. Favorable alternative results remain exploratory.

## Results

On 88 flood turns matched by both estimates, mean absolute timing error fell from 32.56 to 18.77 minutes. On 82 common ebb turns it fell from 29.22 to 21.99 minutes. Unmatched floods fell from 13 to 9 of 103 and unmatched ebbs stayed at 17 of 105.

Velocity error improved on three of four final windows. CM31 in June passed the complete gate. In September its error rose from 0.1477 to 0.1492 m/s and its missed ebb pairs increased from two to six. The primary candidate detected 55 of 209 opposed samples compared with 31 before, with 155 false detections against 135 before.

The exploratory N2-only and regularized alternatives improved velocity error in all four periods, with pooled errors of 0.1836 and 0.1841 m/s. The recent-speed response produced 0.1848 m/s, 66 opposed hits, 121 false detections and 22 lost pairs. None passed every direction and coverage criterion at all sites.

On matched support the primary candidate was closer to measured velocities than both holding the last observation and repeating the last two M2 cycles in all four final windows. Daily scores and unmatched-event counts remain available.

## Physics

The extra lunar frequencies improved timing across diverse periods. The independent vertical response still produced too many false detections and missed some reversals. Four windows at two stations are not four independent estuaries.

## Prediction

The projections used only first-fortnight velocities. No target observation entered the predictors. This is an independent historical timing test within the same USGS archive, with no verified launch availability or published competitor run.

## Decision

No promotion. Retain the adverse CM31 September result and use separate future observations to challenge the promising N2-only and speed-history alternatives.

## Limitations

The data are archived, do not prove real-time receipt, and come from a partial vertical velocity profile. Nearby constituents remain partially unresolved by the short fit. There is no comparison to an issued NOAA forecast.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · No promotion. Retain the adverse CM31 September result and use separate future observations to challenge the promising N2-only and speed-history alternatives.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-lunar-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-observed-lunar-20261229.json)
