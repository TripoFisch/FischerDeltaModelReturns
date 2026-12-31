# Running the first forward test

This is a private forecast lock, separate from the operational solver and public score. The paired predictions stay in a private folder. The dated experiment should receive only the receipt and later aggregate evidence. Keep the SHA-256 printed at lock time in a separate copy and use it for verification.

Use the pinned issue checkout, compiled field reader, repository Python packages and NumPy. With the Python source and compiled extension on PYTHONPATH, set T to tools/validation/delta_salt_forward_20261231. Use a read-only copy of the numerical forecast ledger for the matching service. Set LOCK_PARENT to an existing private directory. The freeze reads no verification database. A historical rehearsal must use the earlier ledger and --rehearse. The prospective scorer refuses rehearsal files.

```sh
python -Bs "$T/test_controls.py"
python -Bs "$T/lock.py" "$STORE/ledger/sf-bay-delta.sqlite" "$LOCK_PARENT"
```

Run the second command only after the scheduled paired publication has completed, within the registered UTC interval. The program refuses overwrites and clock substitutions. The lock is the instant the forecast file was written, rounded up to a whole second. Exclude readings and targets at or before the lock. The methods use only eligible station snapshots and the original paired forecasts. The nominal station checks do not certify the acquisition dates of all original model forcings.

For later verification use the same code, a copy of the then-current observations, a new output folder and the independently preserved digest. The default verification time is the last completed UTC half-day. An explicit --cutoff accepts only an elapsed UTC half-day in Unix seconds.

```sh
python -Bs "$T/score.py" "$LOCK_PARENT/locked-0620" "$DIGEST" "$STORE/fdmr.sqlite" "$RESULTS"
```

Tables distinguish captured and strict cohorts, individual days, elapsed forecasts and stations with all fourteen days. Until the final cutoff, allow only provisional checks labeled by date. Published salinity and conductivity checks must remain separate. Preserve the receipt, the scoring cutoff, observation revision policy and missing station support in the record. The scorer uses the available revisions of each station measurement at verification. Historical reruns therefore require that observation vintage as well.

Four synthetic checks cover late records, immutable digests, premature scoring, rehearsal exclusion, duplicate measurements and partial coverage. The pre-release engineering rehearsal used the earlier 20261231T0115Z publication. The candidate file digest reproduced exactly in an independent pass, and a duplicate attempt was refused. The rehearsal's count of supported sites is not a forecast result.
