# Reproduction

Use `python -B verify_final.py public` from the study directory for the public checksums. This requires only the standard library. For a full numerical rerun use Python and the package versions in [receipts.json](receipts.json) and the separate archives listed in [evaluated.json](evaluated.json). Preserve the original file layout and work in a disposable checkout.

See the [quarter-hour study](../bay_sensor_pulses_20261229/reproduce.md) for the input archives and paths. Restore OFRAW to the earlier [Afterbay release archive](../bay_feather_outlets_20261229/reproduce.md). Use the original [thermal pulse](../bay_pulse_seasons_20261229/reproduce.md) files and the [reservoir heat comparison](../bay_afterbay_heat_20261229/reproduce.md). Set BIOCACHE to the external hourly study cache and QSRAW to the five original 2023 CDEC response bodies and their receipts. The earlier weather, calibration and thermal studies must be available in the same locations. No fetch is needed. From this folder in a POSIX shell run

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
export PX="$PWD/../bay_heat_memory_20261229"
export CP="$PWD/../bay_pulse_seasons_20261229"
export PB="$PWD/../bay_thermal_bands_20261229"
export HZ="$PWD/../bay_afterbay_heat_20261229"
export PYTHONPATH="$PWD:$HZ:$PB:$CP:$PX:$OF:$HP:$GRID:$RI:$LB:$QS:$TG:$MT:$BIO:$TS${PYTHONPATH:+:$PYTHONPATH}"
export SCR=/private/cache/riffle-earlier AZRAW=/private/cache/afterbay-fall
export FECACHE=/private/cache/feather-energy
export PYTHONPATH="$PWD:$PWD/../bay_afterbay_fall_20261229:$PYTHONPATH"
export PYTHONPATH="$PWD:$PWD/../bay_riffle_target_20261229:$PWD/../bay_riffle_reach_20261229:$PYTHONPATH"
export PYTHONPATH="$PWD:$PWD/../bay_afterbay_recovery_20261229:$PWD/../bay_afterbay_turnover_20261229:$PYTHONPATH"
export PYTHONPATH="$PWD:$PWD/../bay_riffle_downstream_20261229:$PYTHONPATH"
export PYTHONPATH="$PWD:$PWD/../bay_riffle_warming_20261229:$PYTHONPATH"
export RSRAW="$SCR" GRCACHE=/private/cache/gridley-boundary
export PYTHONPATH="$PWD:$PWD/../bay_riffle_earlier_20261229:$PYTHONPATH"
export PYTHONPATH="$PWD:$PWD/../bay_riffle_control_20261229:$PYTHONPATH"
export PYTHONPATH="$PWD:$PWD/../bay_riffle_volume_20261229:$PWD/../bay_riffle_hours_20261229:$PWD/../bay_riffle_gaps_20261229:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_final.py all
python -B -W error qm_source.py check
python -B -W error qm_run.py fit
python -B -W error qm_run.py evaluate
python -B verify_final.py all
```

AZRAW holds the public California records for the [later study](../bay_afterbay_fall_20261229/reproduce.md), including each receipt. Keep matching software and source data from the earlier experiments. FECACHE holds the two earlier hourly records referenced in the [Feather energy study](../bay_feather_energy_20261229/reproduce.md). RSRAW points to [the preceding transfer](../bay_riffle_earlier_20261229/reproduce.md) and holds the 20 public historical CDEC responses in their original byte representation and a receipt for each. The joint trial reads these files only. GRCACHE supplies a path for the measurement reader, with no flow forecast used in this test. Use the preserved archive on replay. The [original URLs](../bay_riffle_earlier_20261229/pre.json) identify source and time range but cannot guarantee identical bytes after station corrections. Each step checks existing results without overwriting anything. Only the original study called the pre, choose and end actions to record the three seals.
