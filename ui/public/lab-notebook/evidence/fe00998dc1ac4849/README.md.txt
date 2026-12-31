# A buoy observation can arrive more than once

A buoy download often includes the last 45 days. Suppose we receive a temperature at 02:30 and see the same reading again at 06:00. When checking what was available at 04:45, we should still see that temperature. If a correction first appears at 06:00, the earlier forecast cannot use the correction.

The National Data Buoy Center (NDBC) adapter now uses one transaction per decoded file. For an unchanged observation, the store keeps the receipt of the current version. A different value starts a new receipt, even when the value later returns to an earlier reading. The newest sample in each series also has a refresh time. An old partial file cannot refresh a more recent sample. Missing fields leave existing observations alone. The ordinary writer still handles all other data sources and tagged forecasts.

The change applies only when a new download is processed. It makes no estimate of earlier arrivals lost before adoption. Forecast snapshots and saved scores remain as issued. Use `snapshot_values` to check availability and `latest` to check the newest reading and its last refresh.

## Evidence

The common window runs from 21 December 2026 07:15 UTC to 31 December 04:45 UTC. We used the snapshots at 02:52 and 07:15 UTC on 31 December, verified their hashes and opened both as immutable inputs. The later snapshot contains 32,286 buoy readings in this interval. We replayed the 32,251 samples refreshed after 04:45.

The second collection left only 35 of the 31,871 original readings visible to a retrospective cutoff under the old policy. The candidate retained all 31,871. A recent value was available to hold steady for 32 of 33 series at the historical cutoff. With the old writer none survived the six-hour freshness test at that cutoff. At 07:15 both writers produced the same 33 persistence values. Every measurement time, value, unit, qualifier and latest refresh matched. The 1,228 salt inputs at 16 gauges also matched, including all 100 delayed readings at Grizzly Bay.

| Trial | Original disk time | Proposed disk time | Outcome |
| --- | ---: | ---: | --- |
| Separate transaction per series | 772 ms | 893 ms | Rejected |
| One transaction per file | 791 ms | 403 ms | Passed |
| One transaction with cached table detection | 817 ms | 371 ms | Passed |

Each trial used eight pairs per storage medium in alternating order. The table reports medians. The final version reduced CPU time in the disk test from 72 to 52 ms and in-memory elapsed time from 55 to 44 ms. It changed 448 rows including refresh clocks, down from 32,251. The file replay used 16 transactions in place of 33. Individual untagged lookups took 3.59 microseconds versus 3.13 originally and 5.81 without the cache. The cache remembers only the presence of the optional table. Readers opened before installation can still discover the table.

The snapshots do not identify every original file. During replay, weather fields were grouped only at an identical station and receipt second. Water temperature was handled separately since both file types can contain it. The adapter tests cover those overlapping products, a reversion after a correction, missing fields, transaction failure and a second connection.

Timings measure writes to fresh copies. They exclude the network, file parsing and the forecast solver. The first trial shows why counting changed rows alone cannot establish a speed improvement. These results concern data availability. There is no test of improved forecast skill here.

## Reproduction

Use the repository Python environment, both retained measurement databases, and a fresh output directory. Run from the repository root. The original observation module is checked by SHA-256 before importing it. Set `early` and `later` to the paths of the two original snapshots, and `scratch` to a private writable directory.

```sh
q=tools/validation/river_buoy_clock_20261231
git show 82c2bb4f573e2e3c75f48d2521767a02caf169db:python/fdmr_store/__init__.py > "$scratch/original_store.py"
PYTHONPATH=python python -B "$q/replay.py" "$early" "$later" "$scratch/original_store.py" "$scratch/output"
PYTHONPATH=python python -B "$q/lookups.py"
(cd python && python -B -m pytest -q tests/test_buoy_receipts.py tests/test_store.py tests/test_baseline_archive.py tests/test_ndbc.py tests/test_cnrfc.py tests/test_salt_restart.py tests/test_gauge_forecast.py tests/test_ledger.py tests/test_fetch.py)
```

The files `checks.json` and `timing.csv` describe the final candidate. The `single-` and `uncached-` files preserve the first two trials. Their checks include the exact store hashes. The intermediate implementations are separate private research snapshots. To repeat the independent lookup diagnostic with one of those snapshots, point `PYTHONPATH` at a folder containing that version of `fdmr_store.py`. The three sets of nine lookup timings are in `lookup.json`.
