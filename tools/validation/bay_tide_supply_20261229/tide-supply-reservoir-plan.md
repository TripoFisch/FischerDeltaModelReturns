# Does a receding salt supply set the low-frequency error?

Can a prelaunch change in conductivity move the tidal baseline without carrying the last tidal phase into the forecast?

## Design

Use the local astronomical stress predictor. Compare a shift from the last 25-hour residual, three-day fading, and the earlier agreement-limited 25-hour versus fortnight shift. Compare to the latest 25-hour measured mean plus the astronomical tide and to a purely held 25-hour mean. Move upper and lower conductances independently with no verification-time updates.

As a second mechanism reduce tidal amplitude along with the reservoir level when the location is becoming fresher. Compute the response in concentration and in log odds against fixed bounds of 1 and 60,000 µS/cm. Compare additive, proportional and bounded forms. Include a seven-day trend with a decaying slope, rather than a held offset. Keep the complete target record even when prelaunch observations go stale and declare any missing update.

Predict vertical difference by subtraction on the same pair. Use the frozen harmonic shear comparison and earlier direct difference shift for context. Inspect RMS error in successive 25-hour means separately from tidal variability.

## Evidence and decision

A general correction must beat the local stress control at every eligible site. Retain direct persistence, including winter losses. Compare Bay Point fully supported cases separately and check all qualified lower and upper series.

## Calendar and protection

Source f407f1dbcaf385bf130a9992762c0899e832f061. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Up to two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests or deployment. Forecast issue 00 UTC on day 15 with inputs ending strictly earlier. These replays use revised historic archives and cannot establish as-issued availability. Each historical season has appeared in earlier diagnostic work.

## Limits

A shift in a point series can be weather, river outflow, tides or a sensor change. The inferred reservoir is a proxy without a closed estuary salt balance.
