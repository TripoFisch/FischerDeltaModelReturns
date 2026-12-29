# Does a different model of the lake current work beside South Delta bank storage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lake-banks-delta-20261229.html) · Delta water sources · 2026-12-29 · completed

The combination with turnover memory lowered error at 131 of 233 station periods and on five of six regional starts. Collinsville and western Grant Line were still slightly worse.

## Question

Can the same simulation retain all moving water at Sherman Lake while letting South Delta margins store and release their water?

## Method

Add one of the three previous Sherman Lake velocity-memory laws to each of the three pressure and spreading combinations. Check both the new interactions and the losses at individual sites.

## Measured

Keep Sherman Lake targets Emmaton, Antioch and Collinsville, plus all five South Delta targets, matched comparisons and withheld records.

## Results

Adding single-tide lake memory changed the mean station RMS error from 433.925 to 433.896 µS/cm across 233 station periods. 130 improved and 0 worsened by more than 5%. The mean fell on 4 of six starts. The eight sites withheld during initialization averaged 818.689 against 818.707 before.

Adding full-spectrum lake memory changed the mean station RMS error from 433.925 to 433.893 µS/cm across 233 station periods. 129 improved and 0 worsened by more than 5%. The mean fell on 3 of six starts. The eight sites withheld during initialization averaged 818.688 against 818.707 before.

Adding turnover-based lake memory changed the mean station RMS error from 433.925 to 433.887 µS/cm across 233 station periods. 131 improved and 0 worsened by more than 5%. The mean fell on 5 of six starts. The eight sites withheld during initialization averaged 818.682 against 818.707 before.

Emmaton averaged 861.396 before and 861.265, 861.253, 861.200 µS/cm in the order above. Collinsville averaged 1399.468 before and 1399.535, 1399.539, 1399.570 µS/cm in the order above. Antioch averaged 1278.158 before and 1278.081, 1278.075, 1278.045 µS/cm in the order above.

Doughty Cut averaged 99.023 before and 98.493, 98.434, 98.321 µS/cm in the order above. Grant Line East averaged 134.423 before and 133.870, 133.807, 133.726 µS/cm in the order above. Grant Line Canal averaged 132.060 before and 132.049, 132.069, 132.064 µS/cm in the order above.

Bacon Island averaged 94.254 before and 94.238, 94.238, 94.236 µS/cm in the order above. Victoria Canal averaged 61.144 before and 61.139, 61.137, 61.137 µS/cm in the order above.

No station lost more than 5% in any of seven overlapping windows.

On 231 matched periods Sturgeon averaged 436.117 before and 436.089, 436.086, 436.080 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.060, 853.058, 853.051 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

At Doughty Cut the first two days from August 19 gave 15.801 µS/cm before and 16.443, 16.493, 16.423 after. The previous pairing gave 16.519 with the same 192 readings.

The earlier bank and lagoon pairing averaged 433.90110 µS/cm. The new averages were 433.89580, 433.89277, 433.88706. The alternatives improved 135, 133, 133 of 233 station periods compared with that pairing.

The means with the wave and spreading cases alone were 433.89757, 433.89492, 433.88969 µS/cm. Combining both improved 132, 133, 133 station periods relative to those cases.

The means with the Sherman-only cases alone were 433.92341, 433.92303, 433.92255 µS/cm. Combining both improved 90, 91, 92 station periods relative to those cases.

The largest difference at any station between the combined change in mean concentration and the sum of the separate changes was 9.27e-6, 9.79e-6, 1.31e-5 µS/cm.

## Physics

The lake and South Delta changes acted almost independently on concentration in the fixed water history. The largest interaction was about 0.000013 µS/cm. A change to hydraulic routing could produce different interactions.

## Prediction

The best regional mean fell by 0.038 µS/cm. The corresponding Doughty Cut and Grant Line East gains were about 0.70 µS/cm each. No win count improved. All three variants made Collinsville worse, so none met the local criteria.

## Decision

Keep the lake and South Delta mechanisms separate while testing them. Require a field current profile across Sherman Lake and a better Collinsville comparison before adopting a combined rule.

## Limitations

The water-index contrast at Sherman Lake only suggests different velocities, and the original hydraulic history leaves flow feedback unresolved.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked all six starts against the original controls. Verified the separate pressure, width and velocity components and all matched station masks. Rebuilt the public summaries and checked the file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lake-banks-delta-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lake-banks-delta-20261229.json)
