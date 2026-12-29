# Can channel spreading offset the effect of a restricted bank opening?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lake-banks-wave-20261229.html) · Delta water sources · 2026-12-29 · completed

Extra spreading brought both previously failing pressure delays back inside the 5% loss limit. The shortest delay improved all five South Delta target means, including every full period with Doughty Cut observations.

## Question

Does a finite filling time remain compatible with the earlier width-based gain at Grant Line?

## Method

Run the propagation, restricted-mouth and two-stage pressure responses with the three width-based dispersivities, one combination per physical limit.

## Measured

Compare each pairing with the matching pressure-only and width-only controls at all stations, especially Doughty Cut in the first 48 hours.

## Results

Propagation with one width changed the mean station RMS error from 433.925 to 433.898 µS/cm across 233 station periods. 92 improved and 0 worsened by more than 5%. The mean fell on 4 of six starts. The eight sites withheld during initialization averaged 818.705 against 818.707 before.

Restricted opening with one section interval changed the mean station RMS error from 433.925 to 433.895 µS/cm across 233 station periods. 91 improved and 0 worsened by more than 5%. The mean fell on 4 of six starts. The eight sites withheld during initialization averaged 818.705 against 818.707 before.

Two stages with tidal spreading changed the mean station RMS error from 433.925 to 433.890 µS/cm across 233 station periods. 91 improved and 0 worsened by more than 5%. The mean fell on 4 of six starts. The eight sites withheld during initialization averaged 818.705 against 818.707 before.

Doughty Cut averaged 99.023 before and 98.493, 98.434, 98.321 µS/cm in the order above. Grant Line East averaged 134.423 before and 133.870, 133.807, 133.726 µS/cm in the order above. Grant Line Canal averaged 132.060 before and 132.049, 132.069, 132.064 µS/cm in the order above.

Bacon Island averaged 94.254 before and 94.243, 94.243, 94.243 µS/cm in the order above. Victoria Canal averaged 61.144 before and 61.139, 61.137, 61.137 µS/cm in the order above.

No station lost more than 5% in any of seven overlapping windows.

On 231 matched periods Sturgeon averaged 436.117 before and 436.091, 436.088, 436.083 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.076, 853.076, 853.076 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

Compared with the original modeled pool, the concentration in the exposed water changed by 1.784, 1.802, 1.824 µS/cm and the volume-weighted mean for the whole pool changed by -2.710, -2.737, -2.762. These are model responses without direct lagoon validation.

At Doughty Cut the first two days from August 19 gave 15.801 µS/cm before and 16.443, 16.493, 16.423 after. The previous pairing gave 16.519 with the same 192 readings.

The earlier bank and lagoon pairing averaged 433.90110 µS/cm. The new averages were 433.89757, 433.89492, 433.88969. The alternatives improved 106, 107, 103 of 233 station periods compared with that pairing.

The means with the delay-only cases alone were 433.90083, 433.89936, 433.89918 µS/cm. Combining both improved 69, 72, 73 station periods relative to those cases.

The means with the width-only cases alone were 433.92168, 433.92033, 433.91501 µS/cm. Combining both improved 93, 92, 92 station periods relative to those cases.

The largest difference at any station between the combined change in mean concentration and the sum of the separate changes was 0.016578, 0.028339, 0.049496 µS/cm.

## Physics

The longer response allows the margin to keep draining after the adjacent water starts to rise. The additional spreading changed the direction of the numerical tradeoff, but the concentration records cannot identify the opening width independently.

## Prediction

The shortest delay reduced mean Doughty Cut error on all five supported launches. The longer delays lowered regional error slightly more but raised western Grant Line error. All three continued to miss the first two August days by more than the original run.

## Decision

Retain the propagation delay with one width for a separate test. It needs bank and arm observations and an independent launch. Keep the original settings.

## Limitations

The 88 m and 45.3 m interior diameters are map proxies for storage access. They do not document an actual hydraulic throat.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked all six starts against the original controls. Verified the separate pressure, width and velocity components and all matched station masks. Rebuilt the public summaries and checked the file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lake-banks-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lake-banks-wave-20261229.json)
