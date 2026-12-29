# How to check the travel and supply experiments

## Public numerical check

Run `python quickcheck.py` in this folder using Python 3.13 without optimized mode. It needs only the standard library and checks the 63 source, plan and dependency digests, daily profile sums, directional controls, station identity, common masks, duplicate baseline scores and reported study means. Compare stdout with [checks.txt](checks.txt). The source seals cover the programs and plans as each question opened. For reusable modules in earlier studies use the [frozen source](https://github.com/TripoFisch/FischerDeltaModelReturns/tree/11ecb000cd886c7cc8649b5db1c8aeabf468ec70). A match confirms arithmetic and evidence identity. It cannot reconstruct observations from summary statistics.

## Full calculation with archived inputs

Use the [prior supply guide](../bay_tide_supply_20261229/reproduce.md) for the verified meter, regional history and software dependencies. Keep the exact directory layout of the earlier reconstruction. Use an empty scratch study root. The previous study source remains in VAL/bay_tide_supply_20261229. Copy just these new scripts to the new out directory. Set RESEARCH to the isolated reconstruction root and VAL to the absolute tools/validation path within the frozen source. The prior [profile setup](../bay_forecast_layers_20261229/reproduce.md) produces seven eligible training and verification pairs. Use only the dates listed in [the input inventory](inputs.json). Matching the original revision matters. The hydraulic reconstruction and raw input histories are separate from Git. Do not substitute a newer download for missing inputs.

The graph step reads geometry.json from RESEARCH/input/extract.zip after checking its SHA-256. It uses the compiled channel table, not a gravity model on straight map distances. The original [location list](../bay_reaches_20261229/aligned-locations.csv), [reference distances](../bay_reaches_20261229/aligned-edges.csv) and historical observation controls are needed. The Port coordinate check reads the two existing fields from the relevant archived survey JSON, with file digest verified. Neither that script nor the transfer tests use scores in the survey files to set any parameter.

Use the earlier single-threaded numerical environment including NumPy 2.5.5, pyproj 3.8.0, rasterio 1.5.2 and a C++17 compiler for the pre-existing column tests. No new dependencies were installed for this study.

```sh
set -eu
export ST="$RESEARCH/build/depth-travel"
export C35="$VAL/bay_tide_supply_20261229"
export PRIOR="$VAL/bay_forecast_layers_20261229"
export BAY="$VAL/bay_channels_20261229"
export PYTHONPATH="$ST/out:$C35:$PRIOR:$VAL:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$ST/training" "$ST/target"
for role in training target; do
 for name in 2021-08-CM24 2021-08-TOL 2022-01-CM24 2022-01-CM31 2022-01-TOL 2022-08-CM24 2022-08-CM31; do
    cp "$ST/../forecast-layers/$role/$name.npz" "$ST/$role/"
 done
done
g++ -std=c++17 -Wall -Wextra -Werror -O2 -fPIC -shared -x c++ "$VAL/bay_stratification_20261229/supply.cpp.txt" -o "$ST/supply.so"
g++ -std=c++17 -Wall -Wextra -Werror -O2 -fPIC -shared -x c++ "$VAL/bay_stratification_20261229/stack.cpp.txt" -o "$ST/stack.so"

cd "$ST/out"
ruff check --no-cache --select F,E9 *.py
ruff format --check *.py
for label in travel intrusion uncertainty
do
    python "$label.py"
    python "$C35/stage.py" "$label"
done
python paths.py
for label in partition admittance memory propagation flushing
do
    python "$label.py"
    python compare.py "$label"
done
python resilience.py
python resilience.py score
```

The scripts are deterministic to numerical precision. The profiles use the [earlier read guard and scorer](../bay_tide_supply_20261229/stage.py). The regional [generator](partition.py) checks the four regional digests per issue through [the loader](../bay_tide_supply_20261229/port.py), reads names but no target meter values, and supplies only the prior week to local fits. The archived model trajectory covers the entire future fortnight. Its historical forcing may include information unavailable at issue. Prediction digests precede the [separate verification](compare.py). Each new process verifies the trace data before joining observations. Use each new run's hashes for its own trace checks if BLAS differences change low bits.

[The first graph program](routes.py) encountered a missing bed field before it could score a station. [The executable graph](paths.py) retains absent depth as unavailable, with the scenario fallback documented in the study. Both source seals are preserved. The packaging check used all 13 Python files including that early attempt. Retain UTF-8 and LF line endings. Avoid writing output back into the evidence directory.

The public check recomputes summaries from rounded scores. Regional scores retain six decimal places and scenario summaries retain five. The paired ramp is copied from the archived station table. Check its same-clock construction in [the historical support audit](../bay_reaches_20261229/guarded_support.py). No closer pair was selected after scoring.
