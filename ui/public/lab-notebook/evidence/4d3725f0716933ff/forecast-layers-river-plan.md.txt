# Can the river background follow a receding flood?

The remaining January current errors are biased toward ebb at all three locations. Can a prelaunch residual measure a change in background freshwater flow?

## Design

Subtract the estimated local compound tide from the first fortnight of measured current. Compare a constant residual equal to the last 25-hour average, an exponentially relaxing residual with a three-day time, and a background linear drift estimated across the fortnight and saturating with a seven-day time after launch. Use the same rules for salt differences. Preserve signed anomalies without tuning.

As an independent alternative, fit the local compound regression together with a background linear trend, with slope tapering after launch over seven days. Also keep the last estimated trend level fixed for the future. Use the prior compound prediction for a missing trailing block under half coverage. Preserve the depth contrast of the original current for background-only arms.

## Evidence and decision

Inspect current errors, directional reversal timing and signed bias for both winter and summer, and secondary signed conductivity differences. Require improvement over the compound predictor at all supported current sites without date selection.

## Calendar and protection

Source 6309a0b3d07a467502d90a16276b7fcfcb024f0d. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Up to two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests or deployment. Forecast issue 00 UTC on day 15 with inputs ending strictly earlier. These replays use revised historic archives and cannot establish as-issued availability. Each historical season has appeared in earlier diagnostic work.

## Limits

The residual also contains tide and meteorology. These historical tests do not identify the source of the running mean change.
