# Earlier salt errors on the observation clock

There were 790 station starts with enough history for the previous correction. The old diagnostic used forecasts exactly on a measured quarter-hour timestamp. The new diagnostic finds the most recent eligible forecast bracketing an earlier reading and evaluates the line between the two hourly predictions. It retains a single forecast per reading and records how often no interpolation was needed. The same reading can be used at different subsequent starts. No verification value or clock has been changed.

* **clock_signed** uses the signed median earlier error to limit movement away from the issued prediction.
* **clock_phase** uses the earlier error near the same part of the principal lunar tide if three prior values are available. Otherwise it uses the signed median.
* **calibrated** uses the previous launches of the same software release in the saved cohort. It chooses a fraction of the proposed change between zero and one that minimizes absolute error on readings already available. It retains the full proposal without two prior starts and 12 useful changes spanning 12 hours.

The proposal in all three cases is **lasting** in the [earlier experiment](../delta_drift_context_20261231/README.md). The limits only affect the first 50 hours of model time, including publication delay. The latest panel contains four one-day starts. The third rule had enough information at only the last of those four starts for Antioch, False River and Grant Line Canal. This is a limitation of the saved cohort.

## Verify the experiment

Follow the previous experiment's Python setup, adding its directory and this directory. Use the same frozen ledger and verification archive. Set PRIOR to the earlier private output folder. Choose a new destination.

```sh
python -m pytest -q test_gauge_clock.py
python lock_clock.py PRIOR STORE/ledger/sf-bay-delta.sqlite NEW_FOLDER
python score_clock.py STORE NEW_FOLDER
```

The lock checks each previous supported station and issue, including the prior method's exact matches. It never accesses the verification database. The scorer accepts only the recorded hash, tests all original station-day results and checks that day 14 is unchanged. The **all** panel keeps issued forecasts where a proposed method has no inputs, while **eligible** also reports holding the last value on the same station starts. Exact-time results cover a smaller population. All dates had already been used to develop the research estimate.