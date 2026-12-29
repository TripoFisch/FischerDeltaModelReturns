# Replaying the temperature tests

Use a disposable workspace with the Sturgeon 2.1.3 code and archived experiments identified in the [previous study](../bay_hybrid_20261228/reproduce.md). Place the repository under `src` and a writable scratch directory under `build`. The [input ledger](receipts.json) records every study file, the earlier source and data inputs opened by the replay, their SHA-256 checksums, library versions and script order. The [earlier receipt](../bay_hybrid_20261228/receipts.json) identifies source snapshots and the earlier archives. Some input archives require the original research workspace or rebuilding the previous studies. Online data may since have changed.

Follow the earlier temperature instructions to prepare the transfer arrays in `build` for 2023, 2024 and 2026 only. Copy the v2.1.3 Python packages into `build/thermal/lib`. Restore the exact seasonal_memory.py and weather_memory.py snapshots listed in the earlier receipt at their package-relative paths there. Preserve earlier study files. Run the workspace and weather environment exports from the earlier instructions, keeping the prior study directory on the module search path. Then run these commands in the same shell.

```sh
export TEMPST="$VAL/bay_seasonal_heat_20261228" YEARST="$VAL/bay_thermal_year_20261227"
export EXP="$VAL/bay_heatwaves_20261229"
export PYTHONPATH="$EXP:$RESEARCH/build/thermal/lib:$TEMPST:$YEARST:$PYTHONPATH"
cd "$EXP"
python -B ledger_hw.py verify
python -B ledger_hw.py
python -B ledger_hw.py verify
```

Compare the new and original receipts. Run on a clean copy. The second command replaces the local result files and receipt. Scratch forecast arrays under `build/heatwaves` can be regenerated from the identified inputs. No new weather retrieval or new reserve dates are needed. Different dependencies can cause byte differences, including in rebuilt arrays.

* [Reconstruction](archive_hw.py) checks paired controls within 1e-9°C. [Common scoring](score_hw.py) keeps station and lead axes separate. The expanded function rejoins per-method data with the [shared controls](controls-scores.json).
* [Pulse age](heat_age.py), [stored heat](stores.py), [forecast corrections](corrections.py) and [background supply](background_hw.py) emit hourly forecasts. [Air substitution](diagnose_hw.py) is an isolated diagnostic.
* [Offset sensitivity](sensor_hw.py), [exposure](dose_hw.py) and [uncertainty](bounds_hw.py) check earlier results as they run.
* [Prefix tests](audit_hw.py) omit the later half of each calendar and all target values from predictors, compare every saved daily mean on the earlier half, and verify that recent-error signals are unchanged when the last issue's unfinished observations are removed. [Audit results](audit.json) cover all 43 candidates.
* [Ledger](ledger_hw.py) runs separate processes. [Tables](report_hw.py) draws the method and interval comparisons from the JSON files.

The first internal diagnostic grouped a station axis incorrectly. After correcting that index we added shape checks and verified identical forecast arrays for the initial nine candidates across all six calendars. Those diagnostic results were superseded before the comparison tables were created.

