# Does the shape of the flooded edge matter as a tide rises?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bank-excursion-surface-20261229.html) · Delta water sources · 2026-12-29 · completed

Using the waterline at every elevation improved the regional average by less than 0.02 µS/cm. All three shapes did slightly worse than the previous simple wedge.

## Question

Do waterline widths at intermediate elevations improve on a triangular bank inferred from just the highest and lowest width?

## Method

Integrate the surveyed widening at each level in the short-excursion waterways. Compare the smallest section response, median section response and extrapolation above the high.

## Measured

Compare the earlier short-excursion wedge with the nonlinear volumes, network errors, withheld stations and both matched references.

## Results

The smallest section estimate changed the mean station root mean square error from 433.925 to 433.917 µS/cm across 233 station periods. 105 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.710 against 818.707 before.

Median expansion changed the mean station root mean square error from 433.925 to 433.911 µS/cm across 233 station periods. 103 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.710 against 818.707 before.

Extrapolating above high water changed the mean station root mean square error from 433.925 to 433.907 µS/cm across 233 station periods. 105 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.710 against 818.707 before.

Emmaton averaged 861.396 before and 861.398, 861.400, 861.400 µS/cm in the order above. Collinsville averaged 1399.468 before and 1399.481, 1399.486, 1399.486 µS/cm in the order above. Antioch averaged 1278.158 before and 1278.167, 1278.172, 1278.171 µS/cm in the order above.

Doughty Cut averaged 99.023 before and 99.020, 99.017, 99.017 µS/cm in the order above. Grant Line East averaged 134.423 before and 134.422, 134.420, 134.419 µS/cm in the order above. Grant Line Canal averaged 132.060 before and 132.061, 132.062, 132.062 µS/cm in the order above.

Bacon Island averaged 94.254 before and 94.254, 94.254, 94.254 µS/cm in the order above. Victoria Canal averaged 61.144 before and 61.144, 61.144, 61.144 µS/cm in the order above.

No station lost more than 5% in any of seven overlapping windows.

On 231 matched periods Sturgeon averaged 436.117 before and 436.109, 436.103, 436.099 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.078, 853.077, 853.077 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

Each alternative covered 43–59 reaches per start. Peak occupied volumes ranged over 778.45–1135.26, 1172.73–1690.49, 1191.15–2121.25 thousand m³.

The earlier short-excursion wedge averaged 433.90653 µS/cm. The three new averages were 433.91724, 433.91066, 433.90687. The alternatives improved 99, 90, 88 of 233 station periods compared with that wedge.

On halving the number of integration intervals, the sum of the absolute high-water volume differences was 0.0006–0.0016% of the corresponding sum on the finer grid.

## Physics

The amount above newly flooded ground depends on the width at each level. A widening bank stores much less early in the rise than a fixed fraction of the whole tidal increase. The check against an analytical sloping bank converged as expected. Neither the curve nor that check tells us how freely the shallow edge exchanges salt with the current.

## Prediction

All three changes helped the regional average by less than 0.02 µS/cm. The earlier triangular approximation was competitive with the detailed curves on these same starts. All three increased the error at the eight stations excluded from initialization.

## Decision

Keep the section integration as a diagnostic. Use paired bank and channel velocities to establish when this water is actually separated before changing transport.

## Limitations

Each section uses the mean reach area. There is no direct evidence that the newly flooded margin is fully stagnant or isolated.

The same six historical starts have been studied before. Tiny numerical changes in either direction may be smaller than field measurement uncertainty. These results do not establish future forecast skill.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Recomputed all six development starts from unchanged water. Checked the section integration, the original station masks, matched competitors and budgets. Reproduced the public score summaries and checked their file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bank-excursion-surface-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bank-excursion-surface-20261229.json)
