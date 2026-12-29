# Can slow bank filling and shear memory improve the South Delta together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lake-pressure-joint-20261229.html) · Delta water sources · 2026-12-29 · completed

Combining delayed drainage and reduced shear dispersion increased regional error in all three comparisons. Each exceeded the local loss limit.

## Question

Is the component of modeled dispersion that assumes steady flow redundant once the bank holds water across a reversal?

## Method

Pair three hydraulic delays with three estimates of shear memory without fitting any term. Keep Sherman Lake unchanged.

## Measured

Compare the earlier two-location pairing and the independent components on the same readings, with the network, holding and QUAL controls.

## Results

Propagation with a single tide changed the mean station RMS error from 433.925 to 433.935 µS/cm across 233 station periods. 80 improved and 0 worsened by more than 5%. The mean fell on 3 of six starts. The eight sites withheld during initialization averaged 818.705 against 818.707 before.

Restricted entrance with the full spectrum changed the mean station RMS error from 433.925 to 433.931 µS/cm across 233 station periods. 81 improved and 0 worsened by more than 5%. The mean fell on 3 of six starts. The eight sites withheld during initialization averaged 818.705 against 818.707 before.

Two stores with turnover memory changed the mean station RMS error from 433.925 to 433.996 µS/cm across 233 station periods. 83 improved and 0 worsened by more than 5%. The mean fell on one of six starts. The eight sites withheld during initialization averaged 818.705 against 818.707 before.

Doughty Cut averaged 99.023 before and 98.993, 98.927, 99.604 µS/cm in the order above. Grant Line East averaged 134.423 before and 134.984, 134.880, 135.342 µS/cm in the order above. Grant Line Canal averaged 132.060 before and 132.128, 132.134, 133.522 µS/cm in the order above.

Bacon Island averaged 94.254 before and 94.243, 94.243, 94.243 µS/cm in the order above. Victoria Canal averaged 61.144 before and 61.139, 61.139, 61.145 µS/cm in the order above.

Across seven overlapping windows the counts of losses greater than 5% were 2, 2, 5. The largest such increase was at Grant Line Canal for the September 3 start (days 3–5), from 155.298 to 168.986 µS/cm.

On 231 matched periods Sturgeon averaged 436.117 before and 436.127, 436.124, 436.189 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.076, 853.076, 853.076 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

At Doughty Cut the first two days from August 19 gave 15.801 µS/cm before and 18.092, 18.081, 18.951 after. The earlier mixed bank and newest lagoon pairing gave 16.519 on the same 192 readings.

The earlier South Delta pairing averaged 433.90110 µS/cm. The new averages were 433.93488, 433.93109, 433.99646. Among 233 station periods 93, 95, 89 had lower error than that pairing.

The largest difference at any station between the combined change in mean concentration and the sum of the separate changes was 0.436315, 0.436246, 0.624029 µS/cm.

## Physics

The two changes interacted most at Grant Line East on the August 19 start. Bank trapping and shear memory can both describe delayed water, which makes counting the same effect twice a risk.

## Prediction

The first two combinations reduced full-period error at Doughty Cut but raised both Grant Line errors. In the first two days of August 19 all three made Doughty Cut substantially worse. Small improvements in the narrow DSM2 comparison missed those failures.

## Decision

Reject the three combined variants. Preserve the earlier unmodified water and transport settings.

## Limitations

The assumed memory time can represent the same trapping that the separate water reservoir also represents. The tests are on familiar development data.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked conservation, unchanged controls, all six development starts, the prior masks and the preceding South Delta candidate. Rebuilt the public summaries and verified their digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lake-pressure-joint-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lake-pressure-joint-20261229.json)
