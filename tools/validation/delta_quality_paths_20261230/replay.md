# Replaying the six Delta experiments

Begin at the repository root with the private development bundle PKG, the separate reference observation database REF and a blank private directory W named lab48. Use the project Python environment and matching native extension. Archive access must be read only. Keep all raw rows and hydraulic caches in private scratch. Never open a pickle from another source. The control is bac46efdce3f08a0c78f3aa712ed290d44c2248f. These exercises require archived inputs and are separate from the portable unit tests.

The August through November 2 runs begin at 08 UTC, have a seven-day hydraulic warmup and run for 14 days. November 19 begins at 12 UTC with 13 days and 20 hours remaining in the archived run. Use observation time through the origin for forcing. The database includes later retrievals, and retrospective hydraulic inputs may contain later information. No interpretations about forecasts issued to users should be made from these trials.

## November 19

```sh
set -eu
Q=tools/validation/delta_quality_paths_20261230
ST=tools/validation/delta_heat_mud_20261230
export PYTHONPATH="$PWD/python:$PWD/$ST:${PYTHONPATH:-}"
mkdir -p "$W"/sample "$W"/trial "$W"/temp "$W"/sed
python "$ST/water.py" "$PKG" "$W/network.pickle" > "$W/water.log"
digest=$(awk '/Private cache / {print $3}' "$W/water.log")
python "$ST/boundaries.py" "$PKG/gauges.sqlite" "$W" > "$W/inputs.json"
cp tools/validation/delta_temp_checks_20261230/channel_ids.json "$W/channels.json"
for f in temperature ssc
do
  python "$ST/simulate.py" "$W" "$digest" "$f" > "$W/$f.json"
  python "$Q/extract.py" "$W" "$W" "$f" > "$W/sample/$f.json"
done
```

Rebuild the two private files temp/obs.csv and sed/pairs.csv using the [thermometer instructions](../delta_temp_checks_20261230/README.md) and the [turbidity instructions](../delta_ssc_checks_20261230/replay.md). Use W as the previous solved baseline folder, W/temp and W/sed as station output directories. The original trial reused the existing baseline files with the same hashes. Compare sensor locations against locations.json and verify both identical flags. All input water and study series use UTC.

```sh
for mode in neutral lake cycle neutral-cycle coupled slack inherited
do
  python "$Q/trials.py" "$W" "$W" "$mode" > "$W/trial/$mode.json"
done
python "$Q/compare.py" "$W" temperature neutral lake cycle neutral-cycle > "$W/compare-temperature.json"
python "$Q/compare.py" "$W" ssc coupled slack inherited > "$W/compare-ssc.json"
```

Compare the two scores to comparisons.json and the seven budgets to budgets.json by key. The first seven days select the variant. The remainder checks the same choice.

## Other origins and the combined test

```sh
days="08-19 09-03 10-03 10-18 11-02"
for d in $days
do
  mkdir -p "$W/$d"
  python "$Q/catalog.py" "$PKG" "$W/$d/network.pickle" "$d" > "$W/$d/water.log"
done
python "$Q/prepare.py" "$PKG/gauges.sqlite" "$W" $days
for d in $days
do
  python "$Q/transfer.py" "$W/$d" "$REF"
done
python "$Q/aggregate.py" "$W" > "$W/transfer.json"
for d in $days .
do
  python "$Q/mixture.py" "$W/$d" "$W" "$REF"
  python "$Q/verify.py" "$W/$d" "$W" "$PKG/gauges.sqlite"
done
python "$Q/mixture_summary.py" "$W" > "$W/mixture-report.json"
python -m pytest -q python/tests/test_delta_quality_paths.py python/tests/test_solver_publish.py
```

Compare transfer.json and mixture.json to the two summary files. The mean score gives each station in a period equal weight and then each period equal weight. The common scores restrict both sides to stations with a held reading. Per-origin wired.json reports form the archived wired.json keyed by month and day. Verify the channel digest for each thermal run and independent interpolation for the three supported sediment runs. A missing upstream series excludes a sediment origin. It never implies zero sediment.
