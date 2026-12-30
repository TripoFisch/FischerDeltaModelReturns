# Does a repeated timing mismatch identify a misplaced salt pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-pulse-clock-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The rise and fall of three preceding tides identified a repeatable delay at Emmaton. Shifting only the predicted fluctuation cut five-day error there by 9.1% and improved the watershed average on all six dates.

## Question

Can the observed shape of three preceding tidal days tell us when the next modeled salt pulse should arrive?

## Method

Keep the six recent simulations and phase control, unchanged observations, independent locks, daily checks and the memory study grader. Compare the first 100 forecast quarters to three earlier measured tidal cycles. Use the 24.841202-hour double M2 period already used in the travel study. Linearly interpolate only between valid neighbors in the past. Compare quarters 9 through 90 inclusive using a common set with observations, at least 62 quarters per cycle, over a plus or minus eight-quarter shift. No readings after issue or later model performance inform the shift.

First test the centered correlation between the two waveforms. Then compare their increments to highlight rapid rising and falling limbs. Third compare the orientations of the strongest crossings using the signs of deviations from each series median. Each method requires three cycles with positive best scores, a common nonzero direction of improvement over no shift and a unique winner in each cycle. Take the smallest absolute supported shift in the common direction. For tied, flat, poorly supported or conflicting cycles retain the original forecast.

Shift only the modeled fluctuation relative to the original moving 25-hour mean. Apply the existing 120-hour fading weight to this change and retain the original continuous correction. Clamp endpoints, apply the original nonnegative floor and average equally with the unshifted station estimate. Examine both shifts and clipping. Inspect Emmaton, Antioch, Collinsville, Rio Vista, Jersey Point and Port Chicago, plus all other stations.

Require five-day and full-window mean RMSE and MAE reductions, gains at four or more dates each, no station loss over 5 percent and no lost wins against QUAL or holding. Inspect first and last day, after day five, earlier and transfer dates, and both 21 and 15 paired subsets. Test known delays, early pulses, flat waves, incomplete data and conflicts synthetically first.

## Measured

Number of shifts in either direction, magnitude, changes to errors and matched comparisons.

## Results

Of 219 eligible hydraulic adjustments, the wave test selected 52 delays and 25 advances, the rising and falling limb test 55 delays and 36 advances and the median crossing test 10 delays and four advances. Median magnitude was one hour for the first two tests and two hours for crossings. Negative readings requiring clipping declined from 218 to 207, 209 and 218.

At five days mean station RMSE fell from 283.20 µS/cm to 279.67 for wave timing, 279.44 for the rate of change and 282.53 for crossings. Mean absolute errors fell from 234.99 to 232.18, 232.40 and 234.51 respectively. All improved across all six date averages at five days and overall. No station lost more than 5% or gave up a win over holding on either main comparison.

Across 213 full windows the same errors were 309.12, 307.32, 307.20 and 308.74. The rate method still gained 1.17 to 2.01 after omitting any one station. It cut the day 14 error from 346.96 to 346.32. On the first day it worsened Mallard from 821 to 955 on October 3. The wave method also worsened Jersey Point from 163 to 173 on November 19.

The rate test delayed Emmaton by 60 to 120 minutes on all six starts. Its five-day error fell from 509.99 to 463.54 and the full error from 529.54 to 501.71. Five-day averages also improved at Antioch, Collinsville, Rio Vista, Jersey Point and Port Chicago. Wins over holding increased from 132 to 133 of 210 after five days. Across full windows 139 of 213 still won.

Against DSM2 QUAL over five days the rate method scored 516.33 versus 860.91 with 17 of 21 wins. Across both weeks it scored 574.78 versus 859.41 with 19 wins. On the 15 stricter matches it scored 442.07 versus 606.86 and 485.62 versus 616.17. No comparator result switched sides.

## Physics

Tidal peaks can be displaced even when the level is close. Comparing the rise and fall reduces the influence of a slowly changing offset. A repeatable delay may reflect travel through a reach or where an instrument samples the cross section.

## Prediction

Three historical comparisons met the main screens. The gains are small across the full system and individual daily estimates can still deteriorate. These trials use reconstructed forcing.

## Decision

Retain as offline research candidates. Verify that delayed inputs preserve the gain and test safeguards for a mistimed first day before considering use in a forecast.

## Limitations

A lunar reference period approximates the tidal day. Combined waves and varying river flows can violate that assumption. Historical forcing and reused dates preclude a forecast claim.

## Reproduction

Use the clock guide with the original phase arrays. Nine synthetic checks passed, two forecast runs matched and all outputs were reproduced.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Confirmed the sign using synthetic early and late waves. Checked individual holding wins and the two first-day regressions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-pulse-clock-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-pulse-clock-20261230.json)
