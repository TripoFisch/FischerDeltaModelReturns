# Which tide returns first from the blind residential fingers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lake-motion-lagoon-20261229.html) · Delta water sources · 2026-12-29 · completed

Changing the order of return from the western residential arm altered the modeled pool much more than the nearby gauge errors. All three choices slightly worsened Grant Line Canal.

## Question

Can water retained in the far end of the western arm change the next concentration leaving Discovery Bay?

## Method

Reserve the mapped rear western share at each water level. Follow the water entering as levels rise and release it by three different rules as the tide falls.

## Measured

Measure the exposed pool and the whole-pool response, lag of outgoing side water and effects on Bacon Island, Grant Line Canal and Victoria Canal.

## Results

Complete mixing changed the mean station RMS error from 433.925 to 433.924 µS/cm across 233 station periods. 88 improved and 0 worsened by more than 5%. The mean fell on 4 of six starts. The eight sites withheld during initialization averaged 818.706 against 818.707 before.

Releasing the newest water first changed the mean station RMS error from 433.925 to 433.922 µS/cm across 233 station periods. 78 improved and 0 worsened by more than 5%. The mean fell on 3 of six starts. The eight sites withheld during initialization averaged 818.705 against 818.707 before.

Releasing the oldest water first changed the mean station RMS error from 433.925 to 433.925 µS/cm across 233 station periods. 89 improved and 0 worsened by more than 5%. The mean fell on 4 of six starts. The eight sites withheld during initialization averaged 818.706 against 818.707 before.

Bacon Island averaged 94.254 before and 94.249, 94.243, 94.251 µS/cm in the order above. Victoria Canal averaged 61.144 before and 61.142, 61.139, 61.143 µS/cm in the order above. Grant Line Canal averaged 132.060 before and 132.062, 132.068, 132.061 µS/cm in the order above.

No station lost more than 5% in any of the seven overlapping windows.

On 231 matched periods Sturgeon averaged 436.117 before and 436.117, 436.118, 436.117 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.078, 853.076, 853.078 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

Compared with the original modeled pool, the concentration in the exposed water changed by 0.268, 1.780, 0.117 µS/cm and the volume-weighted mean for the whole pool changed by -0.909, -2.700, -0.568. These are model responses without direct lagoon validation.

Peak side storage across starts spanned 2,179,784–2,620,897 m³. Of the water released by the margin, 11.6%, 3.5%, 11.6% came from the initial inventory. Water that entered after launch and returned within the test stayed 32.09, 8.72, 36.61 hours on average. This excludes water remaining at the end.

## Physics

The newest-first case returns some of the water close to the opening quickly while a substantial reserve can remain in the rear. In that case the modeled concentration rose in the exposed water and fell across the pool as a whole. The difference matters when comparing a point sensor to a lagoon average.

## Prediction

The apparent improvements at Bacon Island and Victoria Canal were at most 0.011 µS/cm to the precision shown. Regional and withheld differences were also tiny. The study has no matched record inside the western arm that can distinguish these return times.

## Decision

Keep the current representation. Compare a synchronized tide and conductivity record at the opening with readings deep inside a finger before choosing a return rule.

## Limitations

The rear arm is a surface-area approximation to volume. These water histories lack an independent conductivity comparison for the moving fraction inside that arm.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked conservation, unchanged controls and all six starts with the prior station masks. Rebuilt the matched summaries and verified file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lake-motion-lagoon-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lake-motion-lagoon-20261229.json)
