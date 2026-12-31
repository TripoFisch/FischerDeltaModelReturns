# Where does upstream flow add value?

The [preceding study](../delta_river_signal_20261231/README.md) estimated a change shared by both upstream gauges. That signal is available before verification. This test asks how much of it should reach the receiving station. The two lags and the historical movement threshold are learned separately from pre-issue measurements at each launch. Neither parameter uses a future reading. Neither is a measured travel time.

For the addition method, apply only the agreed change to the previous steady-envelope forecast. For excess, move toward the earlier agreement estimate by the proportion of that change exceeding an ordinary local change. This proportion is zero for a signal no larger than the median absolute difference in adjacent historical 25-hour means. For residence, relax from the holding control toward the excess estimate over the shorter estimated response lag. For delay, pass the agreed change through a linear reservoir with that lag and then apply the same threshold. Both controls retain the early ramp used in the previous study. Without both supported lags all four use the earlier reference.

## Reproduction

Use the [preceding paths](../delta_river_signal_20261231/README.md) and both experiment folders on PYTHONPATH. NEW_FOLDER must be a fresh directory. The lock first reproduces the prior digest, histories, lags and all seven historical alternatives. The grader reproduces the same 56,418 reference pairs across quantities. The CSV files retain the separate network, station and decision checks.

```sh
python -m pytest -q test_turnover.py
python lock_turnover.py ../delta-river-signal/forecast.jsonl STORE/ledger/sf-bay-delta.sqlite NEW_FOLDER
python score_turnover.py STORE NEW_FOLDER
```

The historical success concerns a trial at the sensors on overlapping, previously explored launches. The flow envelope itself did not pass the [independent variation check](../delta_flow_event_20261231/README.md). The arithmetic count of stations with smaller errors cannot substitute for a new issue, a conserved salt budget or an operational head-to-head score.
