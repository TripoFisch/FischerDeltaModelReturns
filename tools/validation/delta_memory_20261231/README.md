# Reproduce the three first-tide treatments

Use the private archive and Python path from delta_arrival_20261231 and put this directory first. Run the tests, then freeze the estimates using only the ledger and the earlier frozen issue file. The retrospective evaluator is a separate step and requires the original immutable observation snapshot.

```sh
study=tools/validation/delta_memory_20261231
python "$study/test_local.py"
python "$study/local_memory.py" "$store/ledger/sf-bay-delta.sqlite" \
    "$private/ec-transfer/forecast.jsonl" "$private/ec-memory"
python "$study/compare_local.py" "$private/ec-memory" "$store"
```

Past uses previous daily launches whose verification readings were demonstrably available at this nominal issue. Memory uses the measured hour-to-hour retention after removing tidal components. Neighbors uses earlier states at the same station with similar recent changes and harmonic tide. Read the separate low, high, exact-time and all-issue results in summary.csv and the original station counts in stations.csv. The receipt records pre-start support, analog times relative to launch and weights. It contains no raw station history.

The earlier aggregate and station scores must reproduce before the new scores are accepted. The first-tide adjustments end by hour 50 of the nominal run. They cannot improve day 14 itself.
