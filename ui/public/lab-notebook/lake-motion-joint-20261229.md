# Can a single moving-margin rule help across three different tidal settings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lake-motion-joint-20261229.html) · Delta water sources · 2026-12-29 · completed

The separate sites acted almost independently. Combining all three improved the regional mean under two rules but increased error at the withheld sites under every rule.

## Question

What happens when the same direction-dependent storage physics runs at the shoal, the cut and the lagoon at once?

## Method

Combine the three preregistered locations for each of the mixed, newest-first and oldest-first rules. Run the full cases independently.

## Measured

Compare mean station shifts with the sum from the isolated tests, and check the full measured network against holding and QUAL.

## Results

Complete mixing changed the mean station RMS error from 433.925 to 433.920 µS/cm across 233 station periods. 96 improved and 0 worsened by more than 5%. The mean fell on 3 of six starts. The eight sites withheld during initialization averaged 818.745 against 818.707 before.

Releasing the newest water first changed the mean station RMS error from 433.925 to 433.949 µS/cm across 233 station periods. 100 improved and 0 worsened by more than 5%. The mean fell on 2 of six starts. The eight sites withheld during initialization averaged 818.789 against 818.707 before.

Releasing the oldest water first changed the mean station RMS error from 433.925 to 433.913 µS/cm across 233 station periods. 94 improved and 0 worsened by more than 5%. The mean fell on 3 of six starts. The eight sites withheld during initialization averaged 818.737 against 818.707 before.

Collinsville averaged 1399.468 before and 1399.497, 1399.692, 1399.463 µS/cm in the order above. Bacon Island averaged 94.254 before and 94.254, 94.245, 94.256 µS/cm in the order above. Grant Line Canal averaged 132.060 before and 132.052, 132.065, 132.059 µS/cm in the order above.

No station lost more than 5% in any of the seven overlapping windows.

On 231 matched periods Sturgeon averaged 436.117 before and 436.111, 436.143, 436.104 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.082, 853.078, 853.082 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

The largest difference at any station between the combined change in mean concentration and the sum of the separate changes was 6.64e-6, 2.03e-5, 4.24e-6 µS/cm.

## Physics

The largest departure from adding the individual mean concentration changes was about 0.000020 µS/cm. These results concern transport on fixed flows. They leave open the possibility that changing water levels or discharges would connect the effects differently.

## Prediction

The common newest-first rule lowered the matched DSM2 error by about 0.001 µS/cm while it raised the broader average. The other two rules did the reverse. All three kept exactly the original win counts against holding and DSM2.

## Decision

Reject a common drainage rule for all three sites. Check the separate South Delta settings without the Sherman shoal before deciding whether location-specific physics is useful.

## Limitations

The mapped controls represent physically different settings. A common response would still require independent field confirmation.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked conservation, unchanged controls and all six starts with the prior station masks. Rebuilt the matched summaries and verified file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lake-motion-joint-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lake-motion-joint-20261229.json)
