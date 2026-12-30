# Archived weather and water temperature in the Delta

These studies ask whether archived weather improves reconstructed water temperatures. The six starts are open development cases. Only the weather was forecast in advance. Later retrieved measurements and reconstructed river flows make the resulting water temperatures unsuitable as a score of an issued Sturgeon forecast.

## What to reproduce

* [Weather](delta-sky-heat.md) tests the full forecast (A), repeating the last forecast day near day seven (B) and averaging two exchange laws on the same weather (C).
* [Combined heat](delta-sky-combined.md) adds a conducting bed alone, with a volume-limited thermometer adjustment (E), with an unrestricted adjustment (D), and with both the limited adjustment and the two heat laws (mixed).
* [Dry air and wind](delta-sky-deficit.md) returns dew point (H), wind (W) or both (HW) to the missing-weather boundary series. N transfers predicted changes in vapour pressure deficit and wind energy to the preceding local day.
* [Heat attribution](delta-sky-flux.md) holds measured water temperature fixed and uses air observations only in a diagnostic calculation. Signed differences in watts per square metre are forecast-driven minus measurement-driven heating, including interactions allocated across all 24 input orders. These are calculated fluxes. There are no direct heat-flux observations here.
* [Local cycles](delta-sky-local.md) tests a weekly humidity and cloud cycle (L), the weekly cycle plus forecast changes (P), and a humidity adjustment with forecast cloud cover (R).

## Inputs and separation

Use the [temperature cases](../delta_quality_paths_20261230/replay.md), [thermometer checks](../delta_thermal_memory_20261230/README.md) and [single-cycle weather data](../delta_sky_runs_20261230/README.md). Use only trusted locally rebuilt hydraulic caches. The link in each local log verifies consistency and cannot establish the safety of a file received from elsewhere.

Run from the repository root with the native solver installed and Python assertions enabled. Set W to the private case directory, REF to the separate frozen verification database and OUT to a fresh private output folder. Set CACHE to the private output of the upstream weather reconstruction. Use its exact single-cycle driver. The public driver.json is the receipt and contains the original file hash. The public evidence includes the weather input hash, coverage, trial results and matched summaries. Do not publish the raw gauge database, trusted hydraulic caches or temporary arrays.

```sh
set -eu
V="$PWD/tools/validation"
U="$V/delta_sky_heat_20261230"
G="$V/delta_sky_runs_20261230"
DRIVER="$CACHE/driver.json"
export PYTHONPATH="$PWD/python:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:$V/delta_bed_heat_20261230:$G:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir -p "$OUT/atmos" "$OUT/joint" "$OUT/humidity" "$OUT/coastal"
for d in 08-19 09-03 10-03 10-18 11-02 11-19
do
    python "$U/forcing.py" "$d" "$W" "$DRIVER" "$OUT/atmos"
    python "$U/joint.py" "$d" "$W" "$DRIVER" "$REF" "$OUT/joint"
    python "$U/deficit.py" "$d" "$W" "$DRIVER" "$OUT/atmos" "$OUT/humidity"
    python "$U/local_cycles.py" "$d" "$W" "$DRIVER" "$OUT/atmos" "$OUT/coastal"
done
python "$U/pairing.py" "$OUT/atmos" "$REF" > "$OUT/paired.json"
python "$U/joint.py" verify "$OUT/joint" "$OUT/atmos" "$REF" > "$OUT/combined.json"
python "$U/deficit.py" verify "$OUT/humidity" "$REF" > "$OUT/deficit.json"
python "$U/local_cycles.py" verify "$OUT/coastal" "$REF" > "$OUT/local.json"
python "$U/flux.py" "$W" "$DRIVER" "$REF" > "$OUT/flux.json"
python "$U/audit.py" "$OUT"
```

## Reading the numbers

Each gauge contributes one root mean square error in °C for each interval in which it has measurements. The full window requires at least 48 observations at a site. Average equally over eligible gauges, then equally across starts. Read the common rows for comparisons with holding a prior thermometer. This avoids giving the model extra samples when the baseline lacks a prior observation. The smaller subsets in the first hour and first day overlap. The full window stops at the earlier of the final weather target and the last solved hydraulic time.

Only the initial state adjustment in joint.py has access to water readings at simulation time. It requests readings through the start of the run. Verification reads later observations after each run. The independent audit reconstructs means from station scores, compares the same controls and sample supports across experiments, and checks the atmospheric contribution totals.
