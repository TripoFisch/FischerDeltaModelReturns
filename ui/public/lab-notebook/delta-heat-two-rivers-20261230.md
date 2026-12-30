# Does heat from the San Joaquin offset the Sacramento signal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-two-rivers-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Measured San Joaquin temperature changes had very little effect at the inland thermometers. They did not reverse the error added there by the Sacramento adjustment.

## Question

Can changes in the San Joaquin's measured incoming heat explain the inland errors left by the Sacramento replay?

## Method

Compare 14 direct heat replays with the earlier unchanged and Sacramento-only runs. Add the Vernalis temperature change to receiving flows alone and with the Sacramento adjustment. Hold water, atmosphere and pre-issue temperatures fixed.

Use only days with at least twelve matched receiving hours and 80 percent of positive flow covered by hourly proxies. Keep unsupported days unchanged.

## Measured

Seven starts from August through November 2026 include 50,345 paired quarter-hour observations at six thermometers over 332 or 334 hours. Compare station root mean square errors with equal weights within each region, then equal weights across starts.

Vernalis supplied 1,919 supported hours and 80 qualifying days out of 98. September 3 had no support and stayed in the comparison.

## Results

For inland channels, error averaged 0.93802°C unchanged, 0.95433°C with Sacramento, 0.93840°C with Vernalis and 0.95471°C with both. Corresponding station estimates averaged 0.50678, 0.52284, 0.50763 and 0.52369°C.

Adding Vernalis to Sacramento gave five negligible inland differences and two losses. Across all six sites the station errors were 0.54180, 0.53805, 0.54214 and 0.53839°C in the same order. The largest interaction in the simulations was below 0.000001°C RMS.

## Physics

Heat entering from one river can offset another only where the flows reach common water. Test transport separately with a passive tracer.

## Prediction

Later river readings are useful only for diagnosis.

## Decision

Do not apply these measured changes. Track how much new river and drainage water reaches the channels before changing the heat inputs.

## Limitations

These are measured changes after issue, unavailable in a forecast. Hourly proxy temperatures do not resolve subhourly variation. Small effects here do not establish that the source is unimportant elsewhere.

## Reproduction

Run review_branches.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered two-river attribution and comparison requirements before running the new thermal simulations.
- 2026-12-30 · Completed the two-river comparison. Vernalis had too little impact here to explain the inland discrepancy.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-two-rivers-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-two-rivers-20261230.json)
