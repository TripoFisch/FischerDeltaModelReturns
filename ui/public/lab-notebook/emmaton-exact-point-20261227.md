# Does the Emmaton map location improve the exact conductivity sample?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-exact-point-20261227.html) · Delta salinity · 2026-12-27 · completed

Sampling 270 metres upstream of the Emmaton junction reduced both daily and quarter-hour errors in all four periods. The same map rule worsened both measures at Antioch and Port Chicago.

## Question

Was the apparent gain from shifting about 270 metres upstream an artifact of interpolating across the last quarter of the reach?

## Method

Use the coordinates frozen by the previous gauge projection on the identical channel. Sample both the free and initialized simulations using native point interpolation at the projected location, the cell containing the projection and the original output. Include the same two diagnostics at Antioch and Port Chicago. Preserve all endpoints and samples. Verify identical controls and the earlier quarter-point estimate.

## Measured

Compare daily absolute error, signed bias, quarter-hour RMS and within-day RMS in each event, each week and the original lead bands. Compare with holding on shared support. Test whether the exact projected point improves all four events in daily MAE with no increase in any event's quarter-hour RMS, separately for each model state and site. No recommendation for relabeling without independent gauge identity and spatial support.

## Results

Sampling 270 metres upstream of the Emmaton junction reduced both daily and quarter-hour errors in all four periods. The same map rule worsened both measures at Antioch and Port Chicago.

With the original initial update the daily mean absolute error fell from 425 to 376, 542 to 461, 608 to 551 and 466 to 455 µS/cm. The four RMS errors fell from 632 to 538, 944 to 781, 1351 to 1102 and 869 to 787. The earlier interpolated daily estimates were within 4 µS/cm of these results.

The free run improved on both measures in all four periods. The updated run still lost to holding in September and October. In November both updated samples beat holding. At Port Chicago the projected daily errors reached 3225, 4393, 3432 and 1936 µS/cm.

## Physics

A point inside the reach sees different water from the mixed junction. The historical designation RSAC092 deliberately uses the reference output.

## Prediction

The numerical effect is reproducible. Changing locations would also change the comparison with DSM2.

## Decision

Keep the projected point as a diagnostic alongside the existing reference. Preserve all output and gauge definitions.

## Limitations

These are reused development periods with revised readings and some known historical boundaries. They cannot establish issued forecast skill. There is no matched new two-week DSM2 comparison.

The overlay cannot verify the actual sensor position, sampling depth or bank circulation. The first extractor failed on an unrelated composite node identifier before scoring. It was repaired and rerun.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the projected point as a diagnostic alongside the existing reference. Preserve all output and gauge definitions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-exact-point-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-exact-point-20261227.json)
