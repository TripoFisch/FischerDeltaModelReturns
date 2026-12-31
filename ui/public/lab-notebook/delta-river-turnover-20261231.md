# Can we preserve local water until the upstream signal arrives?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-river-turnover-20261231.html) · Forecast verification · 2026-12-31 · completed

Only the rule that waits for a change larger than ordinary local fluctuations passed this historical screen. Its day 14 errors were lower than DSM2 at all 23 conductivity gauges on these previously examined starts. The published Sturgeon forecast did so at seven. The experimental result needs new forecasts and measurements.

## Question

Should the upstream correction replace the slow salt level only when it exceeds normal day-to-day changes or when a new water mass could plausibly arrive?

## Method

The earlier study found that agreement between two upstream gauges helped on day 14 at Mossdale, but using a flat local level wherever they disagreed could harm Freeport. The older starts favored long changes whereas later short starts at Mossdale favored a recent measurement. These are already examined dates. Select no thresholds by station or date.

Use the unchanged delta-river-signal forecasts and matched histories. The shared signal is the difference between the earlier agreement estimate and the earlier level control on the identical grid. Test a direct addition to the earlier envelope forecast. Also test a correction only when its magnitude exceeds the median absolute difference in earlier 25-hour conductivity block means. For this second test, blend toward the agreed level by the excess fraction over that threshold. Test a third rule in which the local water gradually turns over. The initial fraction held follows the previous holding control, relaxing exponentially after day one with the smaller of the two historical response lags. Use the measured change threshold for the new fraction and the earlier envelope if the two gauges provide no evidence of a change. As an independent variation use a distributed delay, averaging the shared signal with a linear reservoir over the shorter response lag before applying the magnitude check. If either lag is unavailable there is no evidence for a timing rule. Do not force any upstream change. Clip concentrations at zero. Keep day one and other stations unchanged. The fitted lags measure covariance, not field travel times.

Verify the previous file and issue histories before freezing estimates. Reproduce all earlier forecasts and scores as before. Require the same full and day 14 gains at Mossdale over issued Sturgeon, DSM2 and the envelope estimate. Require the day 14 candidate to beat simple holding and the level control. Require no greater three-day error at Mossdale and no more than 10 percent loss on any main comparison at Freeport. Require day 14 gains over DSM2 at both gauges and no full or day 14 increase in median network RMSE or pooled absolute error against the earlier envelope. Report sensitivity to removing December 15–17. Even success would only qualify for an independent future test.

## Measured

Concentration scale, supported changes, station and network metrics versus measurements, earlier methods, issued forecasts, DSM2 and holding.

## Results

Day 14 at Mossdale improved from 123.67 to 113.59 µS/cm RMS error. Both issued forecasts scored 116.69. Excluding December 15–17 gave 112.10 against 115.32. At Freeport the change was 18.74 to 18.71 against 19.21 for DSM2.

Over all 14 days at Mossdale the error dropped from 77.05 to 74.67 against 81.01 for DSM2 and 81.02 for issued Sturgeon. On later three-day launches the score stayed at 46.43. Issued Sturgeon was better there at 45.32.

Across 1,855 day 14 conductivity comparisons the pooled mean absolute error fell from 221.01 to 220.26 µS/cm. The median across gauges stayed at 57.57. The full-window average absolute error changed from 143.44 to 143.37 across 51,890 readings.

Direct addition and the residence variant both lost on the later short starts. The delay missed the day 14 goal at Mossdale. All earlier histories reproduced and three calculation tests passed.

## Physics

Ordinary changes at the local sensor can be large enough to obscure small changes inferred from upstream discharge. Waiting for a stronger joint signal helped on the inspected dates. This calculation cannot determine whether a water parcel arrived or how much salt was conserved.

## Prediction

The primary gain over DSM2 at Mossdale was about 2.7 percent on day 14. Freeport barely moved. All stations share an earlier prediction method that is still under evaluation. Dependence among starts, along with earlier selection of that method, may account for much of the count.

## Decision

Advance only the excess rule to a frozen prospective test with both gauges. Leave the active solver, public scorecard and issued forecasts unchanged.

## Limitations

The earlier estimates were selected using the same December archive. Flow is not measured source salinity. Missing meteorology, exports and tributaries can change the relationship between starts.

## Reproduction

Follow README.md and compare the full station tables, omission windows and every row of checks.csv.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Advance only the excess rule to a frozen prospective test with both gauges. Leave the active solver, public scorecard and issued forecasts unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-river-turnover-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-river-turnover-20261231.json)
