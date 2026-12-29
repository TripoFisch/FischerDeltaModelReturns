# Offline replay

Use Python 3.13 and the package versions in [receipts.json](receipts.json). The public checksum test needs only Python's standard library. From this folder run `python -B verify_final.py public`.

The [prior 7-day study](../bay_thermal_weeks_20261229/reproduce.md) must also be present. The numerical replay additionally requires the original archived water and forecast inputs from [thermal source](../bay_thermal_source_20261229/reproduce.md) and [hourly exposure](../bay_spawn_exposure_20261229/reproduce.md). Checksums for the 13 files reused here are in [pre.json](pre.json). Keep water-YYYY.npz at its previous location in the thermal source study. Set BIOCACHE to the separate forecast and Robinson Riffle input cache. Either restore the signed files or reproduce and confirm exact identities first. New station downloads can differ from the original. The issued weather records are already in the earlier hybrid study.

In a disposable checkout enter this study directory and run the following commands using a POSIX shell. The earlier helpers expect SCR to exist. This experiment never fetches new measurements. Do not issue the one-time pre or end commands because they register the original evidence.

```sh
export TS="$PWD/../bay_thermal_source_20261229"
export BIO="$PWD/../bay_spawn_exposure_20261229"
export SCR="$BIOCACHE"
export MT="$PWD/../bay_thermal_weeks_20261229"
export PYTHONPATH="$PWD:$MT:$BIO:$TS"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_final.py all
python -B -W error tg_data.py check
python -B -W error tg_replay.py select
python -B -W error tg_report.py select
python -B -W error tg_replay.py later
python -B -W error tg_report.py check
python -B verify_final.py all
```

The replay regenerates the 2022 gap selection and the 2023 forecast choice and checks each against the frozen one before any later scores. The digest check includes the ledger for comparison dates, issued GEFS fields, original research code, antecedents and archived forecasts.
