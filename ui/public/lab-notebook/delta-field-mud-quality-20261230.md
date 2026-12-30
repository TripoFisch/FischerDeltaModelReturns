# How much do a single sample, depth assignment and laboratory delays change the sediment results?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-field-mud-quality-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

One Mallard water sample accounts for 98.6% of the squared error in its California optical conversion. The published laboratory result remains in the score. Site corrections still failed to transfer after delaying calibration by 90 days.

## Question

Does one unusual sample drive the reported errors, and do individual site corrections survive a time-aware check?

## Method

Keep all eligible samples. Recalculate each station's error after leaving out its single most influential day as a sensitivity check. Inspect the largest discrepancy against USGS dry mass, sample depth, method, other bottles and nearby optical readings.

Require analysis before the first test day for a fixed calibration. Separately allow the latest ten earlier results collected within three years and analyzed at least 90 days before each test. Compare on the same dates. Tighten depth pairs to two samples taken within 15 minutes and split by collection order.

## Measured

Track the share of total squared error, changes in root mean squared error in mg/L, archived methods and the independent timing of optical observations. Compare upper and lower samples, and check for repeat measurements at nearly the same depth.

## Results

On August 9, 2023 the accepted 8.3 ft Mallard grab measured 459 mg/L by evaporation. The California gauge conversion indicated 33.79. Fifteen minutes later a 16.8 ft grab measured 64 mg/L by filtration. The published dry masses were 0.4495 and 0.0653 g. No separate sample volume was found. Neither record was discarded.

California turbidity rose from 22.98 to 32.76 NTU over those 15 minutes. The USGS upper instrument rose from 22.6 to 47.1 FNU and the lower from 26.1 to 47.0 FNU. The preceding hour of USGS coverage was absent. Mallard's root mean squared error is 83.98 mg/L with the day and 10.13 without it. Each other site's largest miss contributed 50% to 71% of squared error.

With a 90-day analysis delay, conversion error fell from 8.05 to 3.66 mg/L at Holland Cut over 20 test days and from 11.77 to 7.79 at Old River over 12. It rose from 7.01 to 10.21 at Turner Cut over 18. The fixed analysis-date test left only nine earlier Old River samples, below the required ten.

With tighter timing, the deeper bottle held more sediment on 43 of 46 Benicia days and 27 of 37 Mallard days. The median differences remained +18 and +3 mg/L. The direction survived both collection orders. There was only one near-repeat pair at Benicia and none at Mallard.

## Physics

The depth contrast survives tighter timing. The discrepancy at one Mallard visit remains unresolved.

## Prediction

Historical optical conversions improve locally with delayed calibration but remain worse at Turner. The experiment cannot assign a forecast error to Sturgeon.

## Decision

Keep the accepted Mallard measurement and flag its influence in interpretation. Seek the original field and laboratory notes before changing its treatment. Withhold general correction and revisit independent Holland Cut and Old River samples as they become available.

## Limitations

Dry mass and suspended concentration come from the same sample. Both optical streams saw changing conditions. The samples differed in collection depth, time and laboratory method. An evaporation analysis can require correction for dissolved solids. There is no evidence here establishing a missed correction or a faulty gauge.

These are follow-up checks on the original historical comparisons. A 90-day delay does not prove a result had become public. The sensitivity run without one date is not a replacement score.

## Reproduction

Recreate the source archive from the public request manifest or use the frozen replies. Run quality.py with their directory and a new JSON path. Compare with quality.json. The regression tests include the first-test-day cutoff, delayed calibration, depth separation and duplicate rejection.

## Record history

- 2026-12-30 · Registered after the first aggregate comparisons raised concerns about large Mallard errors and analysis dates. No individual extreme has been selected or inspected yet.
- 2026-12-30 · The most influential sample used evaporation. Added a metadata and source mass check for that sample before searching it. No reclassification or deletion.
- 2026-12-30 · Verified raw masses, gauge context, collection order and late analysis effects. Corrected the fixed-date test to freeze all records at the first test date and added a regression test. Kept the original score.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-field-mud-quality-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-field-mud-quality-20261230.json)
