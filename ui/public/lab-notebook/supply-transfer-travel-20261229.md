# Could back-and-forth movement spread a shared salt signal farther?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-travel-20261229.html) · Delta salt supply · 2026-12-29 · completed

Counting the full back-and-forth distance gave the largest average gain in this set of tests. It also magnified several large errors that a shorter movement scale had reduced.

## Question

Could back-and-forth movement spread a shared salt signal farther?

## Method

As a deliberate upper opportunity test replace the excursion in the Gaussian reach calculation with the donor’s sum of absolute travel over the previous 25 hours. Use the smaller exp(−ratio²/2) factor, where ratio is the distance to each donor divided by its gross travel. Set zero at zero travel or if either ratio exceeds three. This lets two opposing tidal legs count separately. It can overstate true delivery by repeatedly counting the same water.

## Measured

Agreement between donor and receiving sites across all prior regional and independent-location screens and the published December support.

## Results

Of 70 changes among 233 periods, 48 improved the match. The mean fell from 433.93 to 426.34 µS/cm, and the median from 134.35 to 131.37. Wins against holding rose from 96 to 101 of 231. The last-day mean fell from 434.73 to 427.23 while the median rose from 165.84 to 167.12.

At the six outside withheld stations, seven of eleven changes helped. Across all 36 held periods in that group, mean error fell from 1,067.03 to 1,044.60 µS/cm and median error from 1,092.43 to 1,028.93. On 21 aligned QUAL records mean error moved from 853.08 to 817.58 µS/cm against 859.41, with 16 wins instead of 14.

Sixteen whole periods and 119 overlapping lead comparisons exceeded 5% harm, with three additional checks on QUAL masks. Liberty Island’s November 2 final day rose from 10.49 to 119.43 µS/cm. The shorter excursion scale had limited it to 66.91.

Only Bacon Island and Hood changed in the December check. The mean for the first ten starts fell from 830.45 to 828.65 µS/cm. The five intervening starts lost one DSM2 win, and the worst short-lead Hood error rose from 10.29 to 11.23 µS/cm.

## Physics

Gross motion counts both legs of an oscillation. The same water can pass repeatedly. The gain cannot be interpreted as evidence of actual transport over the full modeled distance.

## Prediction

Better averages and competitor counts over the six earlier starts coexist with major harms. The later dates also fail the predeclared criteria.

## Decision

Reject gross travel as a general correction rule. Preserve the earlier and later losses. No change to water or forecast output.

## Limitations

This is a station correction diagnostic on reused histories. The prelaunch estimate uses gauge timestamps rather than receipt times. The December challenge carries older November metadata and has already been inspected.

## Reproduction

Run python -B supply.py freeze and python -B supply.py neighbors first. Then python -B transit.py travel, python -B supply.py travel. Repeat the December transfer with python -B december.py motion.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all branch checks and the December comparison. The December group selector was corrected before the new group was read. All earlier December outputs reproduced exactly.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-travel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-transfer-travel-20261229.json)
