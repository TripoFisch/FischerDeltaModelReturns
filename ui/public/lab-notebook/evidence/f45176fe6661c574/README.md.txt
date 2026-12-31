# What reaches the gauge over the next tide?

These are short-term adjustments to the [two-river forecast](../delta_river_turnover_20261231/README.md). The previous [low reading study](../delta_salt_tail_20261231/README.md) showed several sustained sequences of overestimates. All dates are historical and have been examined. This is a station forecast experiment. Salt mass in the model is unchanged.

Fit the earlier harmonic tide using the old forecast's recorded history, ending at its last admissible observation. Take hourly medians after removing the fitted oscillation. Use the [same snapshot and station mapping checks](../delta_salt_bands_20261231/README.md). A missing block prevents adjustment. The recent, motion and three rules compare the most recent six hours with the median over 25 hours. Motion adds one conservative signed step based on the last two differences among six-hour medians. Three requires a third agreeing change. Prior phase instead uses half the median change between the last six hours and the same six times 25 hours before. It falls back to the original estimate if fewer than five pairs are present.

The full correction fades after 25 hours and vanishes by hour 50, both measured from the last observation. All proposed adjustments use data available before the issue. Forecast day is measured from publication. Unsupported predictions keep the earlier estimate. Missing earlier trials keep the published value. Negative adjusted concentrations are floored at zero. No tide or future measured concentration enters the fitted history after its cutoff.

## Reproduction

Use the environment for the first interval experiment and add its directory and this one to PYTHONPATH. STORE is the historical verification archive ending on December 31 at 00 UTC. TURNOVER is the unchanged previous experiment.

```sh
python -m pytest -q test_salt_edge.py
python salt_edge.py STORE/ledger/sf-bay-delta.sqlite TURNOVER NEW_FOLDER
python score_edge.py STORE TURNOVER NEW_FOLDER
```

Match the digest in edge.json before scoring. The earlier full-period 56,418 pairs and station errors must reproduce. In station.csv all errors are root mean square in the measured variable. In summary.csv each error is the median of those station errors. Lower is better. The change columns for Freeport and Mossdale give the trial error minus the previous error, in µS/cm. Wins and ties count stations. The eligible rows compare on the common subset with a valid last reading. Exact rows require observation and forecast timestamps to agree. The first two forecast days, day fourteen and both later groups are separate. The changed column counts actual predictions that differ in the comparison.
