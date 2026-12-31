# Retain the receipt of an unchanged CDEC value

The ordering of downloaded data can affect whether an earlier observation can be proved available at the start of a later simulation. In the previous store a second download overwrote the arrival clock even if every value was identical.

## Replay

Use the original private archive from 00 UTC, December 31, with the candidate adapter and store. Run from the model root and add the python folder to PYTHONPATH.

```
python tools/validation/delta_clock_20261231/replay.py STORE NEW_FOLDER
python -m pytest -q python/tests/test_cdec*.py python/tests/test_buoy_receipts.py
```

The timing comparison uses disposable standalone SQLite files with ordinary durability settings. Both writers see the same observation order and the same sequence of simulated receipts. The initial input omits the final hour. The first timed pass adds that hour, then five repeated passes see the same values. The first writer alternates between the two implementations. timing.csv uses zero for the original writer and one for the candidate. A series with a provider flag uses the original writer. Count SQL row modifications separately from accepted observations, physical disk writes or provider request counts. Timings depend on disk contention.

The second test takes the two most recent stored histories for each Delta CDEC conductivity point. Treat the original capture time as conservative proof of availability. The only question is whether an exact repeat in the second history removes that proof in the first. The replay cannot restore an earlier arrival absent from both histories. All time substitutions are confined to the disposable stores and never used for a forecast. capture.csv lists those counts. A separate synthetic suite supplies actual corrections and changing flags, including a value revised back to its original number.

## Scope

The adapter retains the first receipt of the current value of each untagged measurement and refreshes the newest contact separately. The store does not retain multiple revisions. An earlier frozen baseline remains necessary to reproduce a reading that has since been corrected. Empty returns and flagged batches follow the old path. No past clock, actual station history, schedule or score is changed.
