# Replaying the quarter-hour audit

From the study folder run `python -B verify_final.py public` to verify the files present in the repository. This needs only the standard library. The numerical rerun also requires the Python environment in [receipts.json](receipts.json), the original earlier archives and the five 2023 development receipts and response bodies. All input digests are in [evaluated.json](evaluated.json).

Follow the [previous study](../bay_thermal_gaps_20261229/reproduce.md) to locate the water and forecast archives. BIOCACHE holds the separate forecast, instrument metadata and Robinson Riffle records. TS must contain the original thermal study water arrays and raw yearly ZIPs. Set SCR to a clean copy of the five original response bodies and five receipts, named for each station and year. These are external research inputs. A later public download can differ. The original list of possible requests is historical. Do not run acquisition, reapply the original duration assumption, or recreate any seal.

From this folder in a disposable checkout, use a POSIX shell and the same package versions. Make Requests importable in that environment even for this offline replay.

```sh
export TS="$PWD/../bay_thermal_source_20261229"
export BIO="$PWD/../bay_spawn_exposure_20261229"
export MT="$PWD/../bay_thermal_weeks_20261229"
export TG="$PWD/../bay_thermal_gaps_20261229"
export PYTHONPATH="$PWD:$TG:$MT:$BIO:$TS${PYTHONPATH:+:$PYTHONPATH}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_final.py all
python -B -W error qs_source.py check
python -B -W error qs_score.py later
python -B verify_final.py all
```

The scoring script verifies the original metadata and first lock, checks the corrected archive relationships and reconstructs the 2023 selection before scoring the later event records. Every immutable result is compared byte for byte to a fresh calculation.
