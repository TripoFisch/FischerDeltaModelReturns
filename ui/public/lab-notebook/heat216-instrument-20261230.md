# How much does a temperature comparison depend on which point is called the station?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-instrument-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The mapped water temperature position reduced a discrepancy with the Rio Vista instrument register, but none of the four point choices improved the channel-average control across the Delta.

## Question

Does the conductivity position or the independently projected gauge point outperform the temperature register and the simulated channel mean under the current seven archived weather runs?

## Method

Earlier tests compared nominal station distances with channel means. Separate distances for EC and temperature are now apparent, as is a discrepancy between the Rio Vista thermometer register and the CDEC position in the X2 overlay. A along-channel temperature gradient could make this distinction consequential.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

At Rio Vista the thermometer distance gave 0.52434°C direct RMSE. The independent mapped distance gave 0.50288°C. The salinity register gave 0.50007°C and the simulated channel mean gave 0.49345°C. In the point forecast, the projected position gave 0.47750°C against the original 0.47078°C.

The simulated temperature at the thermometer register differed from the Rio Vista channel mean by 0.047–0.105°C RMS depending on launch. Using the independent geographic projection reduced that contrast to 0.017–0.036°C. Neither establishes a true sensor position.

Across all six stations the projected treatment gave 0.81627°C channel RMSE versus 0.81555°C. Station RMSE rose from 0.54180°C to 0.54342°C. Its western channel change was +0.00344°C and the inland change was −0.00242°C. The three alternative registries gave station errors between 0.54301°C and 0.54646°C. Holding gave 0.84688°C.

Replaying all seven forecasts with the additional internal samples produced identical baseline channel temperatures. The sampling choice alone accounts for the changes.

## Physics

Rio Vista appears sensitive to the choice of sampling point. Its independent map position lies hundreds of metres from the line, and none of the supplied positions resolves instrument depth or bank exposure.

## Prediction

The projected point beat the nominal register at the mapped anchors in aggregate but failed to improve all three against the channel mean. It improved the station estimate in just one of seven periods.

## Decision

Keep existing station definitions and report the unresolved distances. Verify sensor metadata and depth before changing the observation operator.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Only MAL, RVB and TRN had usable independent anchor coordinates. The other three stations reverted to the temperature register for this treatment.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_optics.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:58:15.080527+00:00.
- 2026-12-30 · Keep existing station definitions and report the unresolved distances. Verify sensor metadata and depth before changing the observation operator. Recorded at 2026-12-30T16:05:36.466372+00:00.
- 2026-12-30 · Corrected the earlier instrument reproduction link from README to replay. The registered protocol and measurements are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-instrument-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-instrument-20261230.json)
