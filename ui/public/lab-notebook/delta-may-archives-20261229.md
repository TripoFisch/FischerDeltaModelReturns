# Can we recover two earlier springs with enough prior water and weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-may-archives-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

All 44 weather cycles passed and 6,746 earlier station-days supported the paired comparison.

## Question

The short spring result in 2026 represents one set of weather events. Earlier water archives start too late to give a complete 180-day lookback.

## Method

Use the same calendar in 2023 and 2024. Add only December of the previous year to each frozen hourly thermometer archive, use the same sensor, plausibility, conflict and UTC rules. Recover all 45 air fields from one NOAA GEFS c00 run initialized 20 hours before the water issue. Require both index and field modification times no later than issue, matching 2 m temperature, location, valid times and complete fields.

## Measured

Require at least 20 complete weather origins in each year, every station represented in each region and at least 80% of station-days in each group. Check the unchanged measurement mask. No imputation, tuning or substitute dates.

## Results

The 1,980 weather fields had the expected timing. We joined the preceding December to each year of water history. All twelve stations contributed. The four panels had 1,818, 1,804, 1,486 and 1,638 usable station-days out of 1,848 each.

The weakest panel covered 80.4% of possible station-days. MOK supplied just 86 of 308 in 2024. A support assertion reversed date and station axes before scoring. Fixing its indexing retained every saved 2023 prediction and target exactly. The original and corrected hashes are preserved.

## Physics

The history and weather timing meet the requirements for a retrospective comparison. Water delivery times remain unknown.

## Prediction

This validates the inputs and paired support. No skill claim follows from coverage.

## Decision

Accept the clock and common masks for this test. Keep the missing ratios visible.

## Limitations

Sturgeon 2.1.3, development study. Use the existing 12 stations in two groups, 22 daily 08 UTC starts May 26 to June 16 in each of 2023 and 2024. Score the next 336 hours through June 30. Water history stops at issue by measurement time. Original receipt time is unknown. Require at least 18 paired hours for a daily mean. Keep unsupported sites on the reference. Overlapping dates, prior use as input history, and small geographic coverage limit independence. No protected windows or new fitting. Preserve the controls, dates, source records and all adverse changes.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-29 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Accept the clock and common masks for this test. Keep the missing ratios visible.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-may-archives-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-may-archives-20261229.json)
