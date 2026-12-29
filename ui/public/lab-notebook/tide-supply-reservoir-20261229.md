# Does a receding salt supply set the low-frequency error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-reservoir-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A fading supply trend improved all six usable lower conductance cases. Upper probes and the vertical difference did not share every gain.

## Question

Can a prelaunch change in conductivity move the tidal baseline without carrying the last tidal phase into the forecast?

## Method

Use the local astronomical stress predictor. Compare a shift from the last 25-hour residual, three-day fading, and the earlier agreement-limited 25-hour versus fortnight shift. Compare to the latest 25-hour measured mean plus the astronomical tide and to a purely held 25-hour mean. Move upper and lower conductances independently with no verification-time updates.

As a second mechanism reduce tidal amplitude along with the reservoir level when the location is becoming fresher. Compute the response in concentration and in log odds against fixed bounds of 1 and 60,000 µS/cm. Compare additive, proportional and bounded forms. Include a seven-day trend with a decaying slope, rather than a held offset. Keep the complete target record even when prelaunch observations go stale and declare any missing update.

Predict vertical difference by subtraction on the same pair. Use the frozen harmonic shear comparison and earlier direct difference shift for context. Inspect RMS error in successive 25-hour means separately from tidal variability.

## Measured

A general correction must beat the local stress control at every eligible site. Retain direct persistence, including winter losses. Compare Bay Point fully supported cases separately and check all qualified lower and upper series.

## Results

Mean 14-day lower RMS fell from 2,569 to 1,722 µS/cm using an agreement-limited closing shift and a slope decaying over seven days. A held closing residual gave 1,955 and a held single reading 4,012. The trend beat both astronomy and a held reading in all six supported cases.

At Bay Point in January, successive 25-hour mean errors accounted for 85% of the single astronomical error energy. Its 5,850 RMS fell to 2,889 with the trend, 2,879 with an unmodified closing shift and 3,834 with proportional scaling. The full closing shift made August 2021 worse, from 1,231 to 2,011.

Upper-probe mean RMS fell from 1,696 to 1,374 but just three of five beat holding. The signed separation averaged 1,328 versus 1,219 from the earlier direct forecast.

## Physics

A slow change in salt supply explains major losses in the lower water. Its timing can differ at the upper sensor.

## Prediction

Promising lower-probe result on known cases only. The fitted trend cannot establish the cause of a front displacement.

## Decision

Retain the trend for a delay challenge. No change to the transport solver.

## Limitations

A shift in a point series can be weather, river outflow, tides or a sensor change. The inferred reservoir is a proxy without a closed estuary salt balance.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the trend for a delay challenge. No change to the transport solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-reservoir-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-supply-reservoir-20261229.json)
