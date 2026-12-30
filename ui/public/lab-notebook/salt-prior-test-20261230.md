# Can a station test its own tide before launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-prior-test-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Asking a salt correction to improve each half of a preceding week retained a small gain in every calendar group. It cleared the main safeguards on these historical clocks.

## Question

Can a short trial within each station's available history flag the occasions when a salt-pulse correction is likely to fail?

## Method

Keep the previous 13 paired historical starts and 43 gauges. Use only histories before each simulated clock. Refit the original equal lag and guarded echo prediction as of seven days before that clock, retaining the same two-week forecast length as the main curve. Score only the seven days inside the present training history. Pad unavailable earlier history with missing values and never access any later observations. Reproduce the registered nominal common and continuous shape estimates.

Test three prelaunch decisions on the continuous estimate. Require at least 80 percent measured quarters overall and in each selected subperiod. First use it only when a complete earlier week lowers both squared and absolute error. Second require gains in squared error in the first and second halves separately. Third determine the least-squares fraction of the adjustment supported by the earlier week, bounded to zero through one. For a distinct calendar-free check use the preceding three daily observed wave ranges. Allow the common shape only when the current predicted opening interdecile range lies outside all three observed interdecile widths on the same side, and the observed tide is supported for all three. Keep the baseline whenever evidence is missing.

Require improvements in both metrics over the original average over five days and the full interval in both later groups, no reversal in the earlier-cut week and no station-start RMSE worsening over 5 percent across dense main periods. Check day one, day 14, matched QUAL wins, and counts of estimates changed. Dates are reused, so a pass merits further validation only.

## Measured

Station RMSE and MAE, change counts, comparator support and matched calendar performance.

## Results

An earlier trial was possible for 366 of 450 original estimates and 403 of 433 earlier starts. Requiring improvement in both halves changed 115 and 134 predictions respectively. The withheld week could not alter its own predictor in a synthetic replacement test.

Mean recent five-day RMSE decreased from 340.49 to 340.12 µS/cm and the full-window mean from 398.18 to 398.05. Five-day absolute error decreased from 287.04 to 286.78. On the earlier clock, weekly RMSE fell from 325.90 to 325.61. There were no losses over 5 percent in any main dense five-day or complete interval.

Five-day error in 2022 and 2023 decreased from 161.71 to 159.73. The full-window mean fell from 283.48 to 282.78. One first-day loss exceeded 5 percent and the day-14 mean worsened by 0.007. Recent day 14 improved by 0.038. The whole-week and fractional rules both worsened the recent earlier clock. The range-only alternative retained a large five-day loss.

Full-period wins against holding remained 136 of 213 on recent dates. Full-period wins against QUAL remained 14 of 21. On the five better located sites the resulting mean error of 671.96 still exceeded the 616.17 for QUAL. At five days the same sites averaged 539.53 against 606.86.

## Physics

The two halves require a repeatable relationship between modeled and measured salt swings. The check screens variable tide shape without assigning a cause to it.

## Prediction

The change is small. Replaying a predictor one week earlier reuses the archive and cannot demonstrate generalization to a new season or real reporting delays.

## Decision

Retain the split-week rule as a research candidate. Require genuinely separate dates and operational input checks before changing issued predictions. Leave the other three alternatives out.

## Limitations

This tests whether pulse information transfers from one week to another. No later weather, hydraulic forcing or new clock observations are available. A reported timestamp is not a receipt time.

## Reproduction

Repeat the station-only study and earlier self-test with the common guide. Verify controls and hashes before scoring.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Confirmed the original comparison rows, 31 synthetic and historical tests and identical receipts and score files in separate scratch folders.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-prior-test-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-prior-test-20261230.json)
