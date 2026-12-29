# How much water moves slowly at Doughty Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/margin-path-depth-20261229.html) · Delta water sources · 2026-12-29 · completed

Doughty Cut has shallow margins even at low water. Holding the entire estimated slow area back made the error in the first two days of the August run worse. Letting the already wet margin move with the current avoided that loss.

## Question

Can the full depth distribution explain more delayed salt than the small area newly flooded on a rising tide?

## Method

Use vertical slices of all available Doughty Cut sections to estimate the variance in downstream speed. Represent it by a fast center and a side volume with no downstream motion.

## Measured

Report the implied side fraction, rise and fall of the margin, Doughty Cut and Grant Line station errors, uncertainty sensitivity and all regional scores.

## Results

Setting the full estimated side volume apart changed the mean station root mean square error from 433.925 to 433.909 µS/cm across 233 station periods. 107 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.709 against 818.707 before.

Setting just the increase above low water apart changed the mean station root mean square error from 433.925 to 433.904 µS/cm across 233 station periods. 113 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.709 against 818.707 before.

Using the same fraction at all water levels changed the mean station root mean square error from 433.925 to 433.907 µS/cm across 233 station periods. 108 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.709 against 818.707 before.

Doughty Cut averaged 99.023 before and 99.034, 98.940, 99.015 µS/cm in the order above. Grant Line East averaged 134.423 before and 134.457, 134.332, 134.425 µS/cm in the order above. Grant Line Canal averaged 132.060 before and 132.069, 132.060, 132.068 µS/cm in the order above.

Bacon Island averaged 94.254 before and 94.243, 94.243, 94.243 µS/cm in the order above. Middle River averaged 53.243 before and 53.243, 53.243, 53.243 µS/cm in the order above. Victoria Canal averaged 61.144 before and 61.139, 61.139, 61.139 µS/cm in the order above.

The first two days at Doughty Cut from August 19 gave 15.801 µS/cm before and 16.571, 15.727, 16.564 after on 192 readings.

No station lost more than 5% in any of seven overlapping windows.

On 231 matched periods Sturgeon averaged 436.117 before and 436.103, 436.099, 436.102 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.074, 853.074, 853.074 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

Over the first five days on 21 matched station periods, Sturgeon averaged 851.016 µS/cm originally and 851.013, 851.013, 851.013 in the three trials. DSM2 QUAL averaged 860.906. The win count stayed at 14 of 21.

The earlier treatment with the small Doughty margin averaged 433.90406 µS/cm. The three new means were 433.90869, 433.90368, 433.90748. They improved 32, 45, 38 of 233 station periods against that earlier treatment.

Nine sections at Doughty Cut imply that an area equal to 4.20–4.51% of the cross section would need to stand still to explain the estimated spread in speeds at mean volume. Halving the number of area intervals changed the estimated fraction by at most 0.00354 percentage points.

Peak side volumes ranged over 18.61–21.94, 2.53–5.51, 18.97–23.43 thousand m³ across the six starts.

Setting aside the entire increase in water volume over low tide in the earlier study gave 433.88305 µS/cm. The three new methods improved 32, 50, 32 station periods against that method.

Of 107, 113, 108 station periods with smaller errors than the original, 107, 113, 108 survived deletion of any one reading, 103, 109, 103 survived a common 1% gain error in either direction and 101, 107, 102 survived 1% errors chosen separately for every reading. Under that last test 105, 99, 105 losses also remained.

Among the improvements, the median reading changes needed for a tie under independent errors were 11.78, 11.70, 11.89%. The calculation uses the most damaging direction at each time.

Across all trials the maximum volume discrepancy was 3.00e-8 m³ and the largest unaccounted fraction of starting tracer was 4.46e-8.

## Physics

Water close to a sloping bank can move more slowly than water over the deep bed. Keeping the entire slow fraction stationary can overstate its delay. The section data establish a plausible range of speeds, but cannot tell us whether water ever stops.

## Prediction

Keeping only the increase above low water gave the smallest regional error of these three trials. Its advantage over the previous surveyed margin was under 0.001 µS/cm. Its August improvement over the original at Doughty Cut survived deleting any one reading, but independent changes of 0.963% could erase it. All three alternatives raised mean error at the sites withheld from initialization.

## Decision

Keep the original transport. Use measured cross-channel velocities to check how much of this margin continues moving downstream before assigning it to storage.

## Limitations

Manning scaling across vertical strips assumes the same local slope and roughness. An equivalent area with no longitudinal flux is a limiting approximation.

The 1% reading perturbation is a sensitivity test. It does not estimate an instrument’s actual error. The six development starts are reused, so an unseen period would still be required for independent validation.

Tallying all unrounded improvements includes differences too small to matter in practice. Full-period comparisons at Doughty Cut and Grant Line East have five starts each. The November 19 archive has neither meter.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified all six development starts with unchanged water. Checked depth moments, serial mixing, uncertainty bounds, the original station masks, matched competitors and budgets. Reproduced the public score summaries and checked their file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/margin-path-depth-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/margin-path-depth-20261229.json)
