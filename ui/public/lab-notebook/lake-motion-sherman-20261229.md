# Does a rising Sherman Lake carry a different salt signal back on the falling tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lake-motion-sherman-20261229.html) · Delta water sources · 2026-12-29 · completed

Changing the order of drainage made the water spend very different amounts of time in the modeled shoal. Each rule raised regional error and made Emmaton and Antioch worse.

## Question

Can water entering the broad shoal margin later return by a different route through its stored water?

## Method

Partition the modeled volume between a central ribbon and a side margin using the prior image widths. Move only the signed change in the margin's volume at each step.

## Measured

Compare field conductivity at Emmaton, Antioch and Collinsville, all regional stations and simulated exchange volumes.

## Results

Complete mixing changed the mean station RMS error from 433.925 to 433.942 µS/cm across 233 station periods. 61 improved and 0 worsened by more than 5%. The mean fell on one of six starts. The eight sites withheld during initialization averaged 818.745 against 818.707 before.

Releasing the newest water first changed the mean station RMS error from 433.925 to 433.970 µS/cm across 233 station periods. 85 improved and 0 worsened by more than 5%. The mean fell on one of six starts. The eight sites withheld during initialization averaged 818.790 against 818.707 before.

Releasing the oldest water first changed the mean station RMS error from 433.925 to 433.938 µS/cm across 233 station periods. 60 improved and 0 worsened by more than 5%. The mean fell on one of six starts. The eight sites withheld during initialization averaged 818.738 against 818.707 before.

Emmaton averaged 861.396 before and 861.593, 861.664, 861.580 µS/cm in the order above. Collinsville averaged 1399.468 before and 1399.497, 1399.692, 1399.463 µS/cm in the order above. Antioch averaged 1278.158 before and 1278.237, 1278.305, 1278.225 µS/cm in the order above.

No station lost more than 5% in any of the seven overlapping windows.

On 231 matched periods Sturgeon averaged 436.117 before and 436.135, 436.162, 436.130 µS/cm after, against 601.709 for the last reading. All four versions beat the last reading 96 times.

On 21 matched periods the mean was 853.079 before and 853.083, 853.080, 853.084 µS/cm after, against 859.409 for DSM2 QUAL. All four versions beat DSM2 QUAL 14 times. These are historical replays.

Peak side storage across starts spanned 1,573,966–1,893,414 m³. Of the water released by the margin, 9.6%, 2.0%, 9.6% came from the initial inventory. Water that entered after launch and returned within the test stayed 31.31, 9.70, 35.44 hours on average. This excludes water remaining at the end.

## Physics

The visible width constrains a possible storage area. It does not establish that this water carries no along-channel flow. Long delays in the oldest-first case are conditional on water actually returning before the end of the run.

## Prediction

All three choices raised error at the withheld stations. Each improved the regional average on just one of six starts. A slight Collinsville gain from returning the oldest water first did not extend to the other stations.

## Decision

Reject these Sherman Lake storage rules for the operating model. A current survey across the apparent shoal could distinguish throughflow from transient storage.

## Limitations

The prior satellite threshold is an indicator of wet area. The actual longitudinal speed and depth across the shoal are unknown.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked conservation, unchanged controls and all six starts with the prior station masks. Rebuilt the matched summaries and verified file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lake-motion-sherman-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lake-motion-sherman-20261229.json)
