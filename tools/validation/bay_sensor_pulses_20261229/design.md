# Is the hottest hour in the missing data?

The [earlier weekly high test](../bay_thermal_weeks_20261229/README.md) and its [gap sensitivity](../bay_thermal_gaps_20261229/README.md) use hourly temperatures. A single skipped hour cost entire weeks of measurement support. Check event-mode observations directly, including temperatures between hours. Hourly and event-mode readings may be repetitions of the same station feed. They cannot independently establish the accuracy, exposure or representativeness of an instrument.

## Input and timing rules

Use the hourly stations already in those studies. The 2022 California aerial interpretation and the signed station pages describe very different positions on the Feather and Sacramento rivers. Download only previously uncollected CDEC water temperature event histories from KWK, BND, FTA, FOW and GRL in the earlier 2023, 2024 and 2026 summer windows. Reuse the original FRA event observations. Use the original identifiers, units and stamps, preserving flags, duplicates, missing rows and invalid codes. Verify that a station's archived metadata advertised the event sensor before requesting it.

Match exact times. A site and year must have 500 shared observations, agreement at the reported precision on at least 99.9%, no unresolved conflict and a unique minimum in the lag check. We require no contradictory simultaneous temperature for the gap-restoration exercise. Never replace an existing valid reading. A different meter, an adjacent time or a fitted value cannot fill a gap. Preserve the primary 08 UTC day end, 24 standard-time hours or 96 quarter hours. The clock sensitivity changes only the interpretation of observation times.

## Separate tests

Keep the earlier hourly result unchanged. When allowed, insert actual coincident observations into a separate diagnosis, mark those launches and forecasts and keep the parent model fixed. Recompute the seven-day heating correction from historical support only. For denser evaluation require complete quarter-hour histories and target weeks. Compare both hourly and high-frequency temperature predictors on the same supported endpoints and use no future restoration in the predictors.

Select the dense comparison in 2023 by equal-station mean squared error on weekly targets ending on days 7–14. Hold it fixed before processing the 2024 and 2026 event comparisons. Every considered date was already a research period for hourly data. At FTA use only the prior [68°F Feather River study index](../bay_thermal_weeks_20261229/design.md) for late May and June. Exceedance is strictly above 20°C. The count of distinct dates is still dependent because adjacent weeks share samples.

No water-temperature warning, fish response claim, calibration, production change or operational forecast.
