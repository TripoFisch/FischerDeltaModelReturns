# Can twelve earlier tides reduce the artificial startup concentration?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-cycle-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Conditioning the initial concentration with nearly a week of repeated tidal flow cut the error at Holland by about 45 percent when averaged across three dates. The other four sites lost accuracy.

## Question

Can the model supply a spatially varying initial condition from a repeated pre-issue sequence without reducing the available sediment by fiat?

## Method

Run 12 semidiurnal tides at 745 minutes each using only the pre-issue hydraulic clock and supplied concentrations. Transfer the resulting channel and pool concentrations, not any verification sample.

Compare active inherited bed with suspended-only initialization, using no fitted parameters.

## Measured

Use all 17,745 matched quarter-hour optical readings from October 18, November 2 and November 19, 2026. Compare with the original model, the previous depth-weighted route and holding the last Holland reading.

Require lower absolute, root mean square and centered squared errors at Holland on each date. Require both five-site averages to fall for each week and overall, and both averages to fall at the other four sites combined. Veto any station-period loss above one percent.

## Results

Carrying forward the suspended material and bed cut Holland root mean square error from 1.791 to 0.904, 3.763 to 1.953 and 3.113 to 1.936 estimated mg/L. Removing the conditioning bed cut it further to 0.835, 1.733 and 1.548. Both still lost to holding the last reading on every start.

With the bed, five-site error fell from 6.260 to 6.220 but the four other sites together rose from 7.103 to 7.376. Without the bed these became 6.317 and 7.553.

Returning the concentration pattern to the original volumes changed the suspended inventory by +929, +403 and -436 tonnes. The amount of bed material either included or excluded was 12,583, 16,116 and 14,558 tonnes.

The November 2 mean absolute error at Rio Vista rose 41.8 percent with the inherited bed and 47.9 percent without it. Neither treatment passed against either earlier reference.

## Physics

The startup pattern matters. Each individual conditioning and transport run closed within six parts per billion. The reset between them changes water volumes, so these are alternative initial conditions rather than a continuous history.

## Prediction

Both treatments improved the average and the 25-hour departures at Holland. Both worsened eight of fourteen station-periods on both metrics.

## Decision

Retain the existing start. Next test continuous observed pre-issue hydraulics or a mass-preserving transfer, with specific checks of the loss at Rio Vista.

## Limitations

The warmup is synthetic because an observed sequence is repeated. A 745 minute tide need not recur at identical tide height. Predicted suspended matter is an optical proxy.

## Reproduction

Follow the hydraulic and sediment replay instructions in the study.

## Record history

- 2026-12-30 · The original versus zero seed experiment suggested substantial memory. Registered a tidal conditioning run and explicit bed accounting before assessing any recycled starts.
- 2026-12-30 · Completed three pre-issue conditioning runs and six full replays. Counted all inherited bed, volume resets and regressions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-cycle-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-franks-cycle-20261230.json)
