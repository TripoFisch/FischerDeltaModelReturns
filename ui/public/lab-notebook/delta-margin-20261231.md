# How much could one gauge change the Delta verdict?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-margin-20261231.html) · Forecast verification · 2026-12-31 · completed

At day 14, three of the five flow wins survived all sampling checks. The other two changed with small changes to the measurement sample. Fourteen of DSM2’s sixteen conductivity wins held up.

## Question

Can a repeated reading, one publication date or a sensor offset explain an apparent win over DSM2?

## Method

Reproduce all 67,679 pairs and every published station error in delta-halfday-20261231. Use the frozen 31 December 2026 00 UTC comparison only. Work separately at each gauge and quantity in four windows, day one, days two through seven, days eight through fourteen and day fourteen. Preserve repeated targets, all large observations, both forecast versions and the exact observation times. Compare the two forecasts before rounding. Never combine units.

Compute the ordinary paired mean squared error difference, then give every measurement time equal total weight regardless of how many issues predict it. Independently omit each UTC measurement date and each publication date in turn. Remove each individual observed time with every forecast using it. Count reversals and ties and save the range of differences for all three checks. Count a win as stable to sampling only if all four comparisons preserve its strict sign. These are sensitivity tests, not independent significance tests.

Find the smallest common additive change to a gauge's readings that ties the models, with either sign allowed. Separately find the smallest uniform bound on per-reading changes that can create a tie in the worst case, applying the same change to every use of a reading. Verify both analytically derived ties by direct substitution when finite. Compare them with forecast error and do not invent sensor tolerances. Do not identify or drop any reading as faulty. Split each model's squared error into the mean miss in each forecast lead day and variation within it. Record how often a day's measured support is only one reading. Report sparse records separately before interpreting variation. No adjusted forecasts, training, score overrides or promotions in this study.

## Measured

Common gauge and timestamp matches, score differences under grouped deletions and equal weighting, sensor offset bounds and within-day error fractions.

The median forecast error remains a separate measure for each quantity. Every sensitivity is local to one gauge.

## Results

Reproduced all 67,679 paired errors by count and all 420 pairs of station-day root mean square errors. The mean error decomposition initially found no fully supported gauge at day 14. We report that statistic as unavailable and separately show the subset of lead days with two or more readings. All comparisons keep the original measurements. Seven synthetic checks passed.

On day 14 Sturgeon had the lower flow error at all five stations. Only Delta Cross Channel, Sutter and Steamboat retained that result through every check. Georgiana Slough and the Sacramento River above the diversion were sensitive to a single measurement time. At Georgiana the errors were 34.393 and 34.397 m³/s. An offset of −21.04 m³/s applied to every reading would tie the models. An adversarial mix of changes could tie them within ±0.89 m³/s. These are sensitivity limits, not calibration estimates.

Day 14 conductivity favoured Sturgeon at seven sites and DSM2 at sixteen. All seven wins and fourteen losses survived the sampling checks. There were 69 single-reading windows among 552 gauge starts. In the others, the median daily level share of squared error was 82.9%. Bacon Island reached 99.6%, Holland Cut 96.3% and Dutch Slough 95.0%. Emmaton was much lower at 39.1% and Grant Line Canal at 43.2%. On day one the corresponding network median was 77.5%, with no single-reading windows.

At First Mallard, day 14 salinity error was 3.428 versus 3.459 PSU. At Second Mallard it was 2.554 versus 2.548 PSU. The opposite rankings both persisted. Six of 48 starts had one reading on day 14. At least two readings per lead day gave daily level shares of 98.2% and 91.4% for the two sites respectively.

## Physics

The concentration level and within-day variation are separable in the observed errors. A sparse lead day can alias the tide into the mean. The arithmetic cannot attribute the mismatch to any gauge, channel or boundary.

## Prediction

The small day 14 flow differences are sensitive to sampling at two gauges. Most conductivity losses persist across all sampling checks. Neither a small absolute advantage nor these deletion checks prove operational superiority.

## Decision

Keep the measured scores unchanged. Test supply into Holland Cut, Bacon Island and Dutch Slough separately from within-day errors at Emmaton and Grant Line Canal. Require better time coverage before interpreting the daily means physically.

## Limitations

Forecasts overlap. A shared calibration error, a changing measurement bias and a model error are different causes. Sensitivity alone cannot locate a faulty gauge. A lead day spans 24 hours, shorter than two full lunar semidiurnal tide cycles. A daily mean is not a physical measurement of freshwater storage.

## Reproduction

Use the archived store at the cutoff in delta-halfday-20261231 and the instructions in README.md. Run compare.py with a new destination and compare readings.csv and sensitivity.csv.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the measured scores unchanged. Test supply into Holland Cut, Bacon Island and Dutch Slough separately from within-day errors at Emmaton and Grant Line Canal. Require better time coverage before interpreting the daily means physically.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-margin-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-margin-20261231.json)
