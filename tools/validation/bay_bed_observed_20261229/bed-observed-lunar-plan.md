# Can a short record capture the fortnight after a change in lunar forcing?

Do additional lunar frequencies and nonlinear shallow-water terms improve a fourteen-day current forecast without losing reversals?

## Design

The simpler independent-layer harmonics lowered velocity error but missed extra reversals. Freeze the original five frequencies, their common-depth and independent-layer versions, as references. Reconstruct their errors on each earlier supported record. Score all alternatives on the same second-fortnight pairs using only the preceding fourteen days of measured velocities as inputs.

The primary candidate adds the elliptic lunar constituents N2 and Q1 to the independent layers. Also test N2 alone, the primary frequencies plus the nonlinear MN4 and MS4 shallow terms, and a regularized version shrinking only the four added frequencies. Use published constituent rates and no externally derived constituent amplitudes or phases.

For a separate nonlinear alternative drive the shear with a prediction of the common tide, training a short speed-dependent memory from the first fortnight only. Use the same frequencies as the primary candidate. Preserve the predicted column mean. Compare with the primary harmonic mean repeated in both layers to separate astronomical and vertical gains.

Check timing on jointly matched layer reversals, by flood and ebb. Record truth turns, lost turns, eligible hits and opposed currents. Include an independent per-layer crossing count unconstrained by pairs, 14 daily velocity errors, common support against lunar recurrence and the last observations, timing penalties at ninety minutes per lost turn and sensitivity to observation gaps. Verify that changing the target data cannot change predictions.

## Evidence and decision

Use all earlier sites as development. Evaluate June and September 2022 at CM24 and CM31 only once with the same methods. Require at least 80% support per fortnight, twelve paired reversals in each direction, lower velocity RMS and smaller matched time error for each direction than the previous independent-layer forecast, and no additional lost turn in either direction on every supported new record. Report missing support and tradeoffs against the common tide reference too. Only N2 plus Q1 is the primary challenge. Favorable alternative results remain exploratory.

## Calendar and protection

Public NOAA history for Roe Island Channel, Middle Point and Carquinez Strait from 1–28 August 2013, Hudson River Entrance from 1–28 September 2019. Public USGS CM24, CM31 and TOL instruments from 1–28 August 2021, January 2022 and August 2022. All are earlier development records. The same May 2022 CM24 and CM31 measurements are now development records. Freeze every method before a single final test of June 1–28 and September 1–28, 2022 on CM24 and CM31. No new observations or profiles from outside those approved dates. For each 28-day period estimate all site parameters using only the first fourteen UTC days. Freeze methods before opening any June or September data. Score days fifteen through twenty-eight without retuning and show unsupported blocks. Preserve every salt, gate and 2025 holdout. Use revision ff65dbf725efdc0de619ea33758be256a3dae82b. Run on one CPU with 2 GiB in private scratch. Do not publish raw data.

## Limits

The data are archived, do not prove real-time receipt, and come from a partial vertical velocity profile. Nearby constituents remain partially unresolved by the short fit. There is no comparison to an issued NOAA forecast.
