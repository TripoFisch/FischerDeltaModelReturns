# Upstream river pulses and Delta conductivity

The San Joaquin pair is Crows Landing and Newman. The Sacramento pair is Verona and the station below Wilkins Slough. The two upstream forecasts in a pair are shared between the Delta runs. Each pair uses the same publication, release and river fields. The channel 6 and 414 sensors measure conductivity in µS/cm. The forecasts here adjust station estimates only.

Use the [event study](../delta_flow_event_20261231/) Python paths plus this folder and the event study folder. Use the same frozen archives and a new private directory. No observations are read by the lock except history available at issue. The grader uses the original paired station clocks.

```sh
python -m pytest -q test_south_signal.py
python lock_south.py ../delta-flow-event/forecast.jsonl STORE/ledger/sf-bay-delta.sqlite NEW_FOLDER
python score_south.py STORE NEW_FOLDER
```

In the tables, level keeps the forecast’s fast variation around its initial slow level. The held alternative instead approaches the last reading. The other methods add changes to the level control. Lag fits a response to discharge changes at the nearest upstream station. Fixed uses three blocks and analog uses five previous similar flow shapes. Agree and shape_agree require both sensors to support a change in the same direction and take the smaller magnitude. We kept the existing envelope estimate on seven unsupported starts. The coverage record gives the issue, number of paired blocks and fitted lags. A missing slope gives zero change for the corresponding fit. All methods leave the first 24 hours intact.

Full denotes starts with a complete 14-day window. Late covers the later three-day starts. Second covers days 8–14 of the full starts. Without excludes measurement dates December 15–17 UTC. Use the all rows for the intended comparisons, including unchanged predictions. Network RMSE is the median of station RMSEs. Absolute error pools individual readings. Wins count stations with lower RMSE than DSM2 on the identical samples. All are retrospective diagnostics with overlapping launches.
