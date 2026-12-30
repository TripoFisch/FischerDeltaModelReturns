# Rules fixed before reading the eight classifications for the residual positions

Use the original 20 m Sentinel-2 scene classification grid. Only vegetation (4), bare surface (5) and water (6) count as interpreted. Record all other labels separately as exclusions. Reproduce projected pixel indices, assign the containing pixel and use the eight immediate neighbours to test a one-pixel displacement. Retain the fractions of positions that are in previously mapped water, recovered in the current conservative addition, and unsupported. Do not transfer cells or average labels into a calibrated probability.

* Call a centre repeatably wet only with six or more interpretable dates, support from every calendar month in the study at least once and no observed land. Reverse wet and land for the repeatably dry check. Report the stricter all-eight count and mixed and insufficient cases separately.
* Require the same wet criterion independently in each of the nine pixels for the shift test. Tabulate the analogous dry criterion. Report risk of a land return at any neighbour.
* For each matched pair of months report both wet, both dry and both kinds of disagreement. Flag timing candidates only where at least one monthly pair returns water twice and another pair returns land twice.
* Use 50 m as the near-bank diagnostic boundary from the previous atlas and report both sides. Preserve both years and both source areas separately and compare misses with already supported positions under identical rules. Test reproducibility using the same frozen receipts.
