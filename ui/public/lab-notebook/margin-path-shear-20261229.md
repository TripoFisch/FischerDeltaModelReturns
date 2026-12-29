# Can turbulent exchange reach the quiet water at Doughty Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/margin-path-shear-20261229.html) · Delta water sources · 2026-12-29 · completed

Mixing the slower water on both banks reduced Doughty Cut’s average error by 0.11 µS/cm. It also made the first two days in August worse. Turning off the extra downstream spreading hurt that interval even more.

## Question

Does shear-driven mixing between the deep center and the margins reduce the errors of the stagnant-side approximation?

## Method

Use the first transverse diffusion mode with friction velocity, depth and width taken from the channel. Compare circulation along one bank or both banks and omit potentially duplicated spreading.

## Measured

Track exchange rates, local salt transport, the early August challenge, the network and withheld sites with matched competitor errors.

## Results

Mixing along one bank changed the mean station root mean square error from 433.925 to 433.906 µS/cm across 233 station periods. 108 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.709 against 818.707 before.

Mixing along both banks changed the mean station root mean square error from 433.925 to 433.901 µS/cm across 233 station periods. 111 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.709 against 818.707 before.

Omitting the extra Doughty spreading changed the mean station root mean square error from 433.925 to 433.908 µS/cm across 233 station periods. 108 had a smaller numerical error. The mean fell on four of six starts. The eight sites withheld during initialization averaged 818.709 against 818.707 before.

Doughty Cut averaged 99.023 before and 98.987, 98.911, 99.045 µS/cm in the order above. Grant Line East averaged 134.423 before and 134.393, 134.315, 134.432 µS/cm in the order above. Grant Line Canal averaged 132.060 before and 132.066, 132.062, 132.067 µS/cm in the order above.

Bacon Island averaged 94.254 before and 94.243, 94.243, 94.243 µS/cm in the order above. Middle River averaged 53.243 before and 53.243, 53.243, 53.243 µS/cm in the order above. Victoria Canal averaged 61.144 before and 61.139, 61.139, 61.139 µS/cm in the order above.

The first two days at Doughty Cut from August 19 gave 15.801 µS/cm before and 16.565, 16.549, 16.656 after on 192 readings.

Across seven overlapping windows the counts of losses greater than 5% were 0, 0, 1. The largest such increase was at Doughty Cut for the August 19 start (days 1–2), from 15.801 to 16.656 µS/cm.

On 231 matched periods Sturgeon averaged 436.117 before and 436.100, 436.096, 436.103 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.074, 853.074, 853.074 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

Over the first five days on 21 matched station periods, Sturgeon averaged 851.016 µS/cm originally and 851.013, 851.013, 851.013 in the three trials. DSM2 QUAL averaged 860.906. The win count stayed at 14 of 21.

The earlier treatment with the small Doughty margin averaged 433.90406 µS/cm. The three new means were 433.90566, 433.90130, 433.90800. They improved 37, 35, 42 of 233 station periods against that earlier treatment.

On average each five-minute mixing step removed 0.039–0.145, 0.155–0.578, 0.039–0.145% of the difference in concentration between side and center. These ranges are across the six starts.

Of 108, 111, 108 station periods with smaller errors than the original, 108, 111, 107 survived deletion of any one reading, 104, 107, 103 survived a common 1% gain error in either direction and 103, 106, 101 survived 1% errors chosen separately for every reading. Under that last test 104, 102, 105 losses also remained.

Among the improvements, the median reading changes needed for a tie under independent errors were 12.03, 11.59, 12.16%. The calculation uses the most damaging direction at each time.

Across all trials the maximum volume discrepancy was 3.00e-8 m³ and the largest unaccounted fraction of starting tracer was 4.46e-8.

The previous trial that set aside the full tidal increase at Doughty Cut averaged 433.88305 µS/cm. The new alternatives improved 32, 33, 33 of 233 station periods against that trial.

## Physics

The exchange conserves salt and has a timescale set by the width, shear and depth of the channel. It can reduce the contrast with the banks, but cannot restore the water travel time lost when slow water is taken out of the moving current.

## Prediction

The two-bank case improved four of the five available full periods at Doughty, even under the independent 1% reading test. The loss in the first two days of August’s run remained under that test and after deleting any single observation. The mean got slightly worse at the withheld sites. Removing the extra spreading breached the 5% limit at Doughty.

## Decision

Retain the original transport. A measured crossing of the channel during a reversal would help establish whether the two banks actually exchange tracer at comparable rates.

## Limitations

A width-averaged diffusion estimate cannot locate reeds or identify bed roughness at either bank. The coefficient comes from an earlier model assumption.

The 1% reading perturbation is a sensitivity test. It does not estimate an instrument’s actual error. The six development starts are reused, so an unseen period would still be required for independent validation.

Tallying all unrounded improvements includes differences too small to matter in practice. Full-period comparisons at Doughty Cut and Grant Line East have five starts each. The November 19 archive has neither meter.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified all six development starts with unchanged water. Checked depth moments, serial mixing, uncertainty bounds, the original station masks, matched competitors and budgets. Reproduced the public score summaries and checked their file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/margin-path-shear-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/margin-path-shear-20261229.json)
