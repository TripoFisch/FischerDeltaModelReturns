# Replaying the spawning-season exposure tests

From a clean checkout, run `python -B verify_spawn.py` in this directory for the published evidence check. It uses the standard library. The [file list](receipts.json) records source and result SHA256 checksums, with versions and acquisition hashes separately. Original files use LF line endings. The development lock [before.json](before.json) is fixed. Never replace it to make a new download pass.

For an exact numerical replay use an isolated copy with Python 3.13.5 and the library versions in the receipts. Restore the preceding [temperature study](../bay_thermal_source_20261229/reproduce.md) and [tributary study](../bay_tributary_rain_20261229/reproduce.md) and their archived sources. Preserve the variables RESEARCH and VAL and the earlier study import paths. The original seasonal records and USGS fit input come from those archives. Restore only the checked entries listed under separate in the associated research archive `spawn-exposure-inputs-20261229.tar.gz` to the new SCR directory. Keep raw files out of the repository. Run with network access disabled.

```sh
export SCR="$RESEARCH/build/spawn-exposure"
export RAINCACHE="$RESEARCH/build/tributary-rain"
export PYTHONPATH="$VAL/bay_spawn_exposure_20261229:$VAL/bay_thermal_source_20261229:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$VAL/bay_spawn_exposure_20261229"
python -B verify_spawn.py inputs
python -B spawn_inputs.py pilot
python -B spawn_inputs.py station
python -B audit_spawn.py
python -B bank_spawn.py
python -B offset_spawn.py
python -B air_spawn.py
python -B collect_spawn.py dev
python -B prepare_spawn.py
python -B memory_spawn.py
python -B evaluate_spawn.py development
python -B lateral_spawn.py development
python -B stress_spawn.py development
python -B collect_spawn.py challenge
python -B freeze_spawn.py
python -B evaluate_spawn.py challenge
python -B lateral_spawn.py challenge
python -B stress_spawn.py challenge
python -B bands_spawn.py
python -B freeze_spawn.py
python -B report_spawn.py
python -B verify_spawn.py all
```

Private experiments retain raw California responses, archived weather messages, the California aerial view and cropped satellite arrays. The `all` check also verifies three regenerated forecast arrays. The prior 2023 errors alone supply the uncertainty estimates. [2024 future masking](masked-2024.json) and [2026 future masking](masked-2026.json) show the causal checks under alternate clocks. An actor replaying the historical issue knew only measurements with timestamps through launch. Actual delivery time, later gauge revisions and the agency's individual operating orders cannot be reconstructed.

