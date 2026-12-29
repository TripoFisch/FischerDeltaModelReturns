# Can we recover two earlier springs with enough prior water and weather?

Registered before evaluation on December 29, 2026 UTC.

The short spring result in 2026 represents one set of weather events. Earlier water archives start too late to give a complete 180-day lookback.

Use the same calendar in 2023 and 2024. Add only December of the previous year to each frozen hourly thermometer archive, use the same sensor, plausibility, conflict and UTC rules. Recover all 45 air fields from one NOAA GEFS c00 run initialized 20 hours before the water issue. Require both index and field modification times no later than issue, matching 2 m temperature, location, valid times and complete fields.

Require at least 20 complete weather origins in each year, every station represented in each region and at least 80% of station-days in each group. Check the unchanged measurement mask. No imputation, tuning or substitute dates.

Sturgeon 2.1.3, development study. Use the existing 12 stations in two groups, 22 daily 08 UTC starts May 26 to June 16 in each of 2023 and 2024. Score the next 336 hours through June 30. Water history stops at issue by measurement time. Original receipt time is unknown. Require at least 18 paired hours for a daily mean. Keep unsupported sites on the reference. Overlapping dates, prior use as input history, and small geographic coverage limit independence. No protected windows or new fitting. Preserve the controls, dates, source records and all adverse changes.
