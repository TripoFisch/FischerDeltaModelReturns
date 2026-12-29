# Reproduction

Use `python -B verify_final.py public` from the study directory for the public checksums. This requires only the standard library. For a full numerical rerun use Python and the package versions in [receipts.json](receipts.json) and the separate archives listed in [pre.json](pre.json). Preserve the original file layout and work in a disposable checkout.

See the [quarter-hour study](../bay_sensor_pulses_20261229/reproduce.md) for the input archives and paths. Restore OFRAW to the earlier [Afterbay release archive](../bay_feather_outlets_20261229/reproduce.md). Keep the [scene comparison](../bay_afterbay_surface_20261229/reproduce.md) alongside the other studies, with only its public evidence required. Set BIOCACHE to the external hourly study cache and QSRAW to the five original 2023 CDEC response bodies and their receipts. The earlier weather, calibration and thermal studies must be available in the same locations. No fetch is needed. From this folder in a POSIX shell run

```sh
export TS="$PWD/../bay_thermal_source_20261229"
export BIO="$PWD/../bay_spawn_exposure_20261229"
export MT="$PWD/../bay_thermal_weeks_20261229"
export TG="$PWD/../bay_thermal_gaps_20261229"
export QS="$PWD/../bay_sensor_pulses_20261229"
export LB="$PWD/../bay_bounded_heat_20261229"
export RI="$PWD/../bay_heat_traces_20261229"
export OF="$PWD/../bay_feather_outlets_20261229"
export HP="$PWD/../bay_habitat_path_20261229"
export GRID="$PWD/../bay_gridley_boundary_20261229"
export PYTHONPATH="$PWD:$OF:$HP:$GRID:$RI:$LB:$QS:$TG:$MT:$BIO:$TS${PYTHONPATH:+:$PYTHONPATH}"
export SCR="$QSRAW"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_final.py all
SCR="$QSRAW" python -B -W error hz_source.py check
SCR="$QSRAW" python -B -W error hz_tests.py
SCR="$QSRAW" python -B -W error hz_run.py training
SCR="$QSRAW" python -B -W error hz_run.py transfer
python -B verify_final.py all
```

Use the archived response directory for both SCR and QSRAW. Earlier source readers bind their cache on import. The driver compares a fresh calculation to every archived result without overwriting any. The original pre, choose and end commands apply only to the single recording of the input and result seals.
