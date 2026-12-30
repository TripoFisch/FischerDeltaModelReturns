# Delta temperature restart experiments

All results are retrospective. The control is the missing-weather equal-flux fallback at revision `50d2055c1418fb3924b7d08c4ed126036f0a4699`. These scripts do not change any default or write to a runner.

The [pulse protocol](plan.md) was recorded before inspecting pulse results. The [network protocol](network-plan.md) was recorded after seeing the opposite temperature departures on August 19, before testing graph interpolation. For names and quantities see the `temp_checks` entries in the [region configuration](../../../regions/sf-bay-delta/dsm2.toml).

## Inputs

Use the project Python environment and native extension with NumPy and SciPy, and run at the repository root with assertions enabled. Recover the six trusted development hydraulic caches, their matching water logs and the `wired` forcing directories following the [upstream instructions](../delta_quality_paths_20261230/replay.md). Use only the six named origins. Keep the separate reference SQLite archive read-only. Never unpickle an outside file. A hash in a local log verifies consistency only.

Set W to the previous study's directory and REF to the separate reference archive. M must be a new private output directory outside both of them. Do not publish raw measurements or hydraulic caches.

The runners first calculate the modeled states. Only the database timestamps through issue can enter a restart. Warm-up begins with record 1 as in the earlier control. A hydraulic interval ends at its indexed time. The first scored quarter ends 15 minutes after issue. The two control segments must reconstruct every float32 channel value in the [previous run](../delta_quality_paths_20261230/wired.json) exactly. The [earlier station scores](../delta_quality_paths_20261230/mixture.json) also have to match.

## Commands

```sh
set -eu
T=tools/validation/delta_thermal_memory_20261230
export PYTHONPATH="$PWD/python:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
python "$T/checks.py" -v
mkdir -p "$M/graph"
for d in 08-19 09-03 10-03 10-18 11-02 11-19
do
  python "$T/memory.py" "$W" "$REF" "$M" "$d"
  python "$T/network.py" "$W" "$M" "$d"
done
python "$T/evaluate.py" "$M" "$REF" > "$M/report.json"
python "$T/audit.py" "$M" > "$M/audit.json"
python "$T/evaluate.py" "$M/graph" "$REF" --network > "$M/graph/report.json"
python "$T/audit.py" "$M/graph" --network > "$M/graph/audit.json"
```

Compare each report and audit with the corresponding pulse and network JSON files in this directory. Individual six-station arrays stay in scratch. In another environment, compare numeric scores before interpreting archive digest differences. Hydraulic caches use Python serialization and numerical libraries may round differently. Portability tests in `checks.py` require no archived data.

## Reading the files

- Pulse A estimates a common heat input during warm-up. B applies a uniform temperature correction and C uses half of A. Each branch predicts only the opposite group.
- Network D spreads temperature corrections over pre-issue channel and pool exchanges. E also uses local volume replacement. F assigns means by the nearest group on the network. Every branch excludes the target and a partner gauge. The western group includes Mallard Island, Rio Vista and Beldon Landing. The eastern group includes Holland Cut, Old River at Highway 4 and Turner Cut.
- Scores use each station's measured quarters, its channel volume mean in °C and model minus observation for signed errors. Each station contributes its root mean square error and each origin then contributes its mean station error. `pooled` instead weights every reading equally. `shared` excludes stations without a recent measurement and compares all methods and holding the last reading at identical times. `omitted` tests removing one of the six starts, without refitting. `checks` applies the numerical screen to each method. Only the registered primary can earn a follow-up based on that screen.
- Gauges can miss observations, drift or sample only one part of the channel. An apparent difference can include those effects. Serial and spatial correlation limit the evidence to six development episodes, with no estimate of independent forecast uncertainty.
- The audit includes hydraulic and forcing receipts, signed changes at initialization in joules, rejected corrections and the count of later retrievals. The `stations` field maps site names to zero-based array columns. `start`, `end` and `residual` in water budgets are in m³ °C. `exchange_J` is integrated surface heat. `adjustment_J` is the separate analysis increment. The audit verifies that each restarted run carries exactly the declared additional heat within rounding.

## Checking the summaries with no private archive

Run `python -I tools/validation/delta_thermal_memory_20261230/review.py` using only the repository and standard library. Keep assertions enabled. It checks control hashes, support, timing, excluded sites, aggregates and common comparisons. It also prints lead-band errors on identical observations for each available method and persistence. No private file is required for these checks. Rerunning the solver or validating individual gauge observations still requires the archived inputs.

## Testing water initialization with stored bed heat

Read [the joint protocol](bed-plan.md) before proceeding. This test stops before simulation if neither hydraulic interpolation in the network report qualifies. D takes priority over E. The separate nearest-pair idea averages the closest two gauges in link count, splitting exact ties fairly. It sees no regional labels.

The joint study reuses [the original column](../delta_bed_heat_20261230/column.py) in the bed-only study and verifies all channel values against [its A run](../delta_bed_heat_20261230/results.json). Complete the graph runs and scoring first. Keep the same private directories and append the following commands.

```sh
B=tools/validation/delta_bed_heat_20261230
export PYTHONPATH="$PWD/$B:$PYTHONPATH"
mkdir -p "$M/combined"
python "$B/column.py"
for d in 08-19 09-03 10-03 10-18 11-02 11-19
do
  python "$T/combined.py" "$W" "$REF" "$M" "$d"
done
python "$T/combined.py" "$M" "$REF"
```

Compare the resulting report and audit with the combined JSON evidence. The joint report checks each method against three separate numerical references in `comparison`. The screen includes a lead-band guard in addition to the graph checks. In joint budgets, `exchange_J` is net heat received by the water including bed contact. `air_J` is the atmospheric contribution alone. A positive `bed_change_J` means energy has moved into sediment. The code keeps the sediment state through issue and resets only the flux tallies.
