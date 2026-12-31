# Can earlier tides tell us which salt estimate to trust?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-rehearsal-20261231.html) · Forecast verification · 2026-12-31 · completed

Testing the tide correction against the preceding days helped at Antioch and False River on the latest starts. It still failed at Grant Line and gave worse first-day forecasts on the older launches.

## Question

If a station has already been through two or three tides, can we test the next-day correction on those periods before applying it?

## Method

Use only the sealed Delta clock experiment and its pre-issue model ledger. Verify that the earlier corrected series, matching counts, publication time and admitted history for each eligible start reproduce the earlier study. No new observation source is available to this method. For each start use three consecutive 25-hour observation blocks ending at the latest admissible reading. Rehearse the next tide in each block. Train on readings at least one actual station reporting lag older than the beginning of the block and on nothing in or after it. Estimate tide and recent mean by the previously tested amplitude-adjusted harmonic method. Score these forecasts against measurements in the block. Compare with earlier published Sturgeon forecasts interpolated to the same observations using the clock study's publication and gap rules. The first block may be partially covered by the clock rule. This is a test inside the available history. It is not proof that these observations were available at the earlier hypothetical starts.

Use three alternatives to the lasting forecast. With at least 12 matched values spanning 12 hours per block, and at least two qualifying blocks, estimate the fraction of the tide correction that minimizes absolute error, taking the median fraction across blocks. Separately test a binary alternative that switches to the published curve whenever the tide estimate failed to beat that curve in a majority of usable blocks. For the third alternative compare only the ranges and shapes by removing each block mean separately before estimating the fractions. Limit only the varying part of the lasting correction in this case, keeping its mean over the first 25 nominal hours. Clamp any negative concentration to zero. Return to the unaltered lasting estimate by hour 50. Retain it from the start when support is missing.

Freeze predictions, support and method definitions before scoring. Apply the earlier clock study's evaluation unchanged for each new estimate. Require the same paired counts and the same day 14 scores. Require first-day, three-day and recent one-day gains on both median gauge RMSE and pooled absolute error versus lasting with no full-window or exact-time regression. Require at least half the gauges to beat published Sturgeon and DSM2 in each main window and no gauge over 10 percent worse than the issued values. Evaluate conductivity and salinity separately. Report the weak sites at Antioch, False River and Grant Line. Do not change any historical or pending forecast.

## Measured

Number of independent pre-start time blocks, error in each tide reconstruction, candidate weights, station error and typical and pooled errors on all paired verification points.

## Results

Of 790 supported station starts, 762 had two or more usable earlier blocks. The three synthetic checks passed and 56,418 full-window pairs reproduced. All methods left the day 14 scores unchanged.

Choosing the size of the correction on the preceding blocks reduced the latest one-day median conductivity error from 33.21 to 32.22 µS/cm. It beat DSM2 at 19 of 23 gauges, up from 15. The average absolute error fell from 128.64 to 123.62.

At Antioch this rule reduced the latest RMSE from 923.43 to 818.91 µS/cm, below DSM2 at 825.73. At False River the error fell from 215.75 to 194.65, still above DSM2 at 192.34. Grant Line fell only from 123.54 to 121.81, against 97.37 for the issued model.

On the earlier 24 starts the first-day median worsened from 21.71 to 23.91 µS/cm. Adjusting only the swings gave 22.05 and the binary choice 23.81. None passed the joint checks for conductivity or salinity.

## Physics

At Grant Line, the recent local tide estimate could have a good average while its changing part disagreed with the next tide. Earlier success cannot establish which water mass will occupy the canal after a change in supply.

## Prediction

Two rules improved the latest short starts overall, but none protected Grant Line and the longer historical panel together.

## Decision

Reject all three as default replacements. Preserve the existing prospective file. Test the separate contribution of freshwater supply to the longer errors.

## Limitations

The recent archive combines historical software versions. Tide hindcasts use values available at the main issue, not authenticated earlier versions of those values.

Variation over a few days does not represent all tides. The same historical windows informed earlier decisions.

## Reproduction

Use the sealed delta-drift-clock archive and the same forecast ledger, then the unchanged verification store. Follow README.md for diagnostics and scoring.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Reject all three as default replacements. Preserve the existing prospective file. Test the separate contribution of freshwater supply to the longer errors.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-rehearsal-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-rehearsal-20261231.json)
