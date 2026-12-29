# How far does the tide actually move the water at each donor?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-excursion-20261229.html) · Delta salt supply · 2026-12-29 · completed

Allowing for the distance traveled during the preceding tide reduced some of the largest failures. It still transferred too much salt error to Liberty Island.

## Question

How far does the tide actually move the water at each donor?

## Method

The simple graph treats five kilometres the same at a quiet slough and a fast river. Use the original Gaussian reach approximation from prepare_cloud.py for each donor. Divide the along-channel distance by the prelaunch 25-hour range of integrated signed speed at that donor. Use zero if the range vanishes or the ratio exceeds three. Otherwise multiply the common correction by the smaller of the two exp(−ratio²/2) factors. This imposes the weaker link as a limit on the shared discrepancy. A tidal range gives a longitudinal scale that can be short when the previous tide reversed. There is no new tuning parameter.

## Measured

Agreement between donor and receiving sites across all prior regional and independent-location screens and the published December support.

## Results

Of 233 station periods, 66 changed and 45 improved. Regional mean error fell from 433.93 to 427.70 µS/cm and the median from 134.35 to 131.13. Wins over holding increased from 96 to 100 of 231.

At the six outside withheld gauges, seven of eleven changes improved the result. The mean across 36 periods fell from 1,067.03 to 1,054.52 µS/cm with an unchanged median. On aligned QUAL readings the mean fell from 853.08 to 834.56 µS/cm against 859.41 for QUAL, with 16 wins out of 21 instead of 14.

Twelve whole-period comparisons exceeded 5% harm. Across all leads there were 100 such regional comparisons and three on QUAL masks. The last-day mean fell from 434.73 to 430.25 µS/cm. At Liberty Island on November 2, last-day error rose from 10.49 to 66.91. The same test without the distance adjustment gave 130.54.

The older November travel estimate produced no December site loss over 5% and preserved competitor wins. Only two of 29 conductivity records changed. Mean error dropped between 1.02 and 1.09 µS/cm on the four sets of nominal hours 6–119, but two groups retained the earlier median.

## Physics

Backtracking during a tide makes the range of integrated velocity shorter than the total distance traveled. This reduced some false transfers. A donor speed does not show which branch carried a parcel.

## Prediction

The movement screen helped more sites than it hurt, but left serious individual failures. The December repeats cannot displace the broader test.

## Decision

Reject automatic transfer by excursion length. Retain the separate evidence on overshoot and keep all operational estimates unchanged.

## Limitations

This is a station correction diagnostic on reused histories. The prelaunch estimate uses gauge timestamps rather than receipt times. The December challenge carries older November metadata and has already been inspected.

## Reproduction

Run python -B supply.py freeze and python -B supply.py neighbors first. Then python -B transit.py excursion, python -B supply.py excursion. Repeat the December transfer with python -B december.py motion.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all branch checks and the December comparison. The December group selector was corrected before the new group was read. All earlier December outputs reproduced exactly.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-excursion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-transfer-excursion-20261229.json)
