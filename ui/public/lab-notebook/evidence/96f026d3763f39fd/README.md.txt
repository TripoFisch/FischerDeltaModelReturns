# When a station repeats an unchanged reading

Both numerical snapshots are read-only. The second snapshot limits the shared interval to 237.5 hours ending at 04:45 UTC on 31 December. Observation sources are CDEC, NDBC, USGS and NOAA tide stations. Predicted tides are excluded. The first sample must already have an eligible receipt. A repeat is counted as lost only when a later cutoff query cannot find the same version because the collection time moved. This does not mean a station went down, that an archived forecast changed or that the issued model actually omitted this reading.

For a separate timing check, copy each buoy series into an in-memory SQLite database. Apply that series' newer receipts once, then repeat with a new database. Compare a conventional upsert with a conditional upsert and a separate current endpoint contact. All row counts include the extra contact writes. The timing excludes input parsing, snapshot reads, network and disk I/O. The SQL is a small stand-alone comparison. The real store has multiple series and different indexes.

```sh
q=tools/validation/river_receipt_identity_20261231
python -m pytest -q "$q/test_receipt_trial.py"
python "$q/receipt_trial.py" "$earlier" "$later" "$out"
```

See support.json for identities, counts and exact clocks. The two local measurement databases are required to reproduce the network totals. Elapsed seconds in repeat.csv vary by hardware and load. Nothing here overwrites an original receipt.
