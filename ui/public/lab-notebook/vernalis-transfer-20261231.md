# Can the separate tributary clocks transfer to the San Joaquin?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/vernalis-transfer-20261231.html) · Forecast scoring · 2026-12-31 · completed

The Feather update did not transfer to Vernalis. Adding the two missing tributary distances shortened the error slightly, but holding the last reading still won on both first-day and 14-day discharge.

## Question

Does the observed wave plus tributary guidance improve the day at Vernalis when the two gauges sit far upstream of the confluences?

## Method

We used the original measured station histories, guidance and pre-start acquisition cutoffs at Crows Landing, Modesto and Ripon. We used only the readings available at Vernalis by each nominal issue for the outlet update. The original archive lacks an issued downstream comparison for the December starts. Two identically labelled CNRFC columns at Vernalis made a provider comparison ambiguous.

The first route treats tributary gauges as though they were at the confluences. The second adds 26.77 km from Modesto and 23.99 km from Ripon before each wave joins the San Joaquin. We extended the calculated path 1.50 km beyond the drawn model endpoint to the Vernalis gauge. Pre-2026 area visits provided a fixed velocity law at each donor. No outlet tuning took place.

Four tests verified step arrival, constant flows, the two clock orders, equivalence to the previous input bridge and rejection of future time stamps. The 26 starts all passed the history screen. One still had an incomplete first day.

## Measured

Common measured discharge in m³/s, mean signed and absolute error, root mean square error, distinct target counts, first-day wins and omitted-launch sensitivity. The latest incomplete day and sparse full events are separate.

## Results

Across 25 complete days and 2,255 verified pairs, holding gave a root mean squared error of 11.426 m³/s. Treating the gauges as confluences gave 11.483. Including the tributary reaches gave 11.451 and raised mean absolute error to 1.06 against holding at 0.84. It won on 10 starts and lost on 15. The unadjusted route gave 14.346. The direction-agreement alternative gave 11.423 and 0.82, too small a gain to clear one percent.

For 12 completed runs and 15,010 matches, the two branch errors were 18.225 and 18.218. Holding scored 15.503. Restoring full tributary distances helped with quiet periods but hurt the newest complete days, where the branch gave 2.800 against 1.057 for raw change. There was an improvement on the final partial launch, with 3.011 against holding at 7.361. This launch is outside the gate.

As a separate check on the earlier Feather result, removing any one launch still left a pooled first-day gain. Even with the most influential launch removed, the Feather branch scored 4.313 against holding at 5.744. That finding does not transfer the method to Vernalis.

## Physics

The two tributaries have distinct paths. Our calculated time from Ripon was 12 to 14 hours and from Modesto 22 to 28 hours. Accounting for the added distance alone could not resolve the outlet error.

## Prediction

The modest improvement over raw flow did not survive comparison with holding. The very large gap between absolute and squared errors warrants inspection of individual observation times and their context.

## Decision

Reject a general rollout of the Feather branch method. Keep the sealed Feather studies unchanged. Audit the largest Vernalis readings and the duplicate provider columns separately.

## Limitations

The static section data include only measurements through 2025 but the local copy was refreshed December 30. The outlet had no baseline snapshot, so its history is reconstructed from surviving time-stamped readings with an explicit acquisition cutoff. This is a development test.

Verification periods overlap and use original unedited measurements. This experiment does not establish gauge failure, missing volume, independent seasonal skill or a direct victory over an agency model.

## Reproduction

See README.md for the original paired input manifests and the private replay commands. Compare both clocks using summary.csv and leave-one-launch results in leverage.csv.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject a general rollout of the Feather branch method. Keep the sealed Feather studies unchanged. Audit the largest Vernalis readings and the duplicate provider columns separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/vernalis-transfer-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/vernalis-transfer-20261231.json)
