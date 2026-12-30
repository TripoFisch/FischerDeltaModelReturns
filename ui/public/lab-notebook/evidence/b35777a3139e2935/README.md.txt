# Checking water temperature propagation

Use the [registered study](plan.md) before interpreting these numbers. This is a retrospective development experiment. The September 18 start is a separate transfer check on a date previously used for bed heat. No sediment heat storage is used in this experiment.

From the repository root, run the evidence checks with only Python's standard library.

```sh
python -I tools/validation/delta_travel_heat_20261230/review.py
```

Use assertions throughout. The offline check reads anonymized summary statistics, control receipts and supporting study files. It verifies timing, exclusion, observation counts, heating budgets, station means and the common last-reading comparison. It cannot validate raw sensor traces without the private measurement archive.

## Reading the evidence

`results.json` keeps six development dates separate from September 18. The eligible runs use every thermometer with sufficient history at issue. A gauge can therefore inform predictions of its own future temperatures. The paired runs drop one gauge on each side together and score only that excluded pair. The persistence comparison always has the advantage of access to the target thermometer before issue, even in the paired cases.

The first six issues and unmodified reference forcing use revision `50d2055c1418fb3924b7d08c4ed126036f0a4699`. August 19, September 3, September 18, October 3, October 18 and November 2 begin at 08 UTC in 2026 with 14 days of subsequent observations available to score. November 19 begins at 12 UTC with only 332 subsequent hours in the replay. A seven-day warm-up precedes each issue. Only measurements at or before issue can initialize the temperature state. Hydraulic information and retrieval times are retrospective.

- The control is the existing fallback for absent forecast weather, without any additional water-temperature correction.
- D and E are earlier interpolation methods. D averages temperature discrepancies over the links carrying water. E also uses channel or pool volume to reduce corrections in slowly exchanging water.
- T attenuates each of the D contributions with estimated transit time. U uses donor transit times directly. V discounts propagation against the net current. Each method updates only the water at issue. The signed solver transports it thereafter.
- The unit is °C. Signed errors are model minus observation. A point sensor can differ from a whole-channel temperature. A valid unflagged gauge value is evidence with that limitation.
- For each station and period, first compute root mean square error on matched 15-minute readings, then average those errors across stations. Finally give each issue the same weight. In the common columns, all methods use only stations with an observation in the last 25 hours through issue. A score on all observations can differ from the score on common observations.
- In `audit.json`, hours are shortest-path estimates using directional means of the preceding 25 hours. A missing path is null. A small flow in one direction can yield a time vastly longer than a tide. Such estimates suppress corrections to near zero. They are proxies for information transfer and cannot infer a measured water age. Stores and signed residuals in water budgets use m³ °C. Signed heat adjustments and atmospheric exchanges use joules.
- The earlier D and E runs are checked by their [full-input scores](../delta_tidal_initial_20261230/scores.json) and [paired scores](../delta_thermal_memory_20261230/network-report.json). Their saved array digests, observation matches and control columns have to agree. Only the additional September D and E runs contribute to this experiment's count of new pathways.

## Rebuilding from the private archives

Use the project Python environment with NumPy, SciPy and native dependencies. For preparatory scripts include the earlier water, heat and archive tools in the search path.

```sh
export PYTHONPATH="$PWD/python:$PWD/tools/validation/delta_thermal_memory_20261230:$PWD/tools/validation/delta_quality_paths_20261230:$PWD/tools/validation/delta_heat_mud_20261230:${PYTHONPATH:-}"
```

Keep every cache private. Never unpickle outside data. The code requires trusted locally generated hydraulics with matching logs.

Prepare W from the earlier [six development controls](../delta_quality_paths_20261230/replay.md), PKG from the corresponding development bundle, REF from the read-only verification archive and P as a private work directory with these inputs.

1. Recreate the [water initialization experiments](../delta_thermal_memory_20261230/README.md) using `$P/heat` as their output directory. Keep the six graph arrays under `$P/heat/graph`.
2. Use [restart.py](../delta_tidal_initial_20261230/restart.py) with W, REF, `$P/initial` and each of the six issue keys to recreate the all-eligible-gauge arrays. Keep the original timestamps unchanged.
3. Use [the additional extraction](../delta_bed_heat_20261230/season.py) with PKG and `$P/season/09-18/network.pickle`, recording the local digest in the adjacent water.log. It produces `operated-quality.json` directly inside the September folder. Verify the unadjusted receipt against [the archived control](../delta_bed_heat_20261230/september.json). Only the unmodified atmospheric control is used.

With a fresh private M directory, run the commands below. The September a and b suffixes split work across otherwise identical runs. Part a computes the full eligible case and first excluded pair. Part b computes the other two pairs. The scorer verifies the controls and metadata before combining columns.

```sh
set -eu
U=tools/validation/delta_travel_heat_20261230
T=tools/validation/delta_thermal_memory_20261230
export PYTHONPATH="$PWD/python:$PWD/$T:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$U/checks.py" -v
mkdir -p "$M/eligible" "$M/paired"
for d in 09-18a 09-18b 10-18 11-02 08-19 11-19 09-03 10-03
do
  python "$U/replay.py" "$W" "$REF" "$M" "$P" "$d"
done
python "$U/grade.py" "$M" "$REF"
```

Compare the resulting `scores.json` with the saved `results.json` and compare both audit files. The independent September-only report can also be generated using `--september`. The first six controls and the additional control are verified at every channel and saved time. The archives are necessary for exact replication.
