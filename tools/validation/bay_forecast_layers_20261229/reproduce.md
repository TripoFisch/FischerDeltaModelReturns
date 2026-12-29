# Replaying the two-layer forecasts

These are local instrument tests based on revision `6309a0b3d07a467502d90a16276b7fcfcb024f0d` on 29 December 2026. Start with `python -B quickcheck.py` from this directory. Compare stdout with [checks.txt](checks.txt). This standard-library audit verifies 67 references to source and plan hashes, checks the training, verification and forecast counts and recomposes issue errors from daily results. It checks the decomposition of current error into mean and half-difference terms and the column conservation tolerances. It cannot reconstruct observations or authenticate publication time from a hash. The registration records describe the order of the work.

## Private replay

Create a new scratch directory. Set RESEARCH to its absolute path and VAL to the pinned repository's absolute tools/validation directory. Use the raw [USGS sources and prior receipts](../bay_bed_density_20261229/inputs.json) following steps 2 and 3 of [the gauge guide](../bay_bed_density_20261229/reproduce.md). Keep the unmodified ZIP at `$RESEARCH/build/bed-observed/raw/observed.zip` and exact 00095 files at `$RESEARCH/build/bed-density/raw` with names from [the 18 receipts](../bay_bed_density_20261229/water.json). Match identities before comparing results. Keep any provider revisions separate. The analysis uses no CDEC, NOAA, gate or protected salinity records. It reads only the selected velocity profiles from the ZIP after checking the archive identity and indexing timestamps and bin ranges.

Use Python 3.13.5, NumPy 2.5.5, rasterio 1.5.2, pyproj 3.8.0 and g++ 14.2.0 as in [the column study](../bay_stratification_20261229/reproduce.md). Keep the original reports separate. Copy these Python scripts to a new `$RESEARCH/build/forecast-layers/out` and run the commands there with the same source tree. No downloads or external calls occur in this computation.

```sh
export ST="$RESEARCH/build/forecast-layers"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$ST/out"
export PYTHONPATH="$ST/out:${PYTHONPATH:-}"
g++ -std=c++17 -Wall -Wextra -Werror -O2 -fPIC -shared -x c++ "$VAL/bay_stratification_20261229/supply.cpp.txt" -o "$ST/supply.so"
g++ -std=c++17 -Wall -Wextra -Werror -O2 -fPIC -shared -x c++ "$VAL/bay_stratification_20261229/stack.cpp.txt" -o "$ST/stack.so"
python cutoff.py
python engine.py
python evaluate.py baseline
python drivers.py
for m in residual analog sky constituents advection distortion river hybrid
do
  python "$m.py"
  python evaluate.py "$m"
done
```

First freeze [cutoff.py](cutoff.py) and the baseline. Older source snapshots preserve three stopped attempts. [early.py](early.py) imported the profile module before its dependencies were available, [first_score.py](first_score.py) had the scoring dependency order wrong, and [prejson.py](prejson.py) stopped serializing a NumPy logical value. Only [engine.py](engine.py) and [evaluate.py](evaluate.py) produced the issued baseline in this record. Their [source seal](issued.sha256) preserves that pairing. The early hash lists point at archived filenames. Use only the commands above. Subsequent preregistrations used results of earlier development trials. Check the included plan hash for each trial and its imported dependencies in the earlier seals.

## Timing and data boundaries

- The same issue at midnight UTC on day 15 separates two sets of 1,344 quarter hours. The previous USGS reader verifies conductivity hashes and indexes its permitted month plus two early days. Only the two 14-day segments are exported to separate files here. Processing a historical file does not demonstrate it had been released at launch.
- [engine.py](engine.py) receives only the training dictionary and a generated calendar. It writes predictions plus digests before [evaluate.py](evaluate.py) joins target files. The final [hybrid test](hybrid.py) additionally blocks ordinary Python opens of target paths during generation. That guard checks the actual prediction path. It does not make these development windows blind. The separate [substitution study](drivers.py) deliberately reads observations during integration and writes only a conditional report.
- Each `*-predictions.json` holds training and prediction hashes and diagnostics. Digests cover sorted string keys and contiguous array bytes. Exact numeric hashes can change with linear algebra libraries. Keep a fresh output directory and compare equivalent numerical results if the toolchain differs.
- [Astronomical code](sky.py) uses [Schlyter's orbital elements and perturbations](https://stjarnhimlen.se/comp/ppcomp.html) and a linear UTC approximation for sidereal angle. See the [US Naval Observatory rotation convention](https://aa.usno.navy.mil/faq/GAST). Longitude and fixed phase delays enter through the local cosine and sine coefficients. The code asserts orbital bounds and checks an exactly represented synthetic signal. The effect of neglected ephemeris terms is unmeasured.
- Distortion and river background are distinct branches. The final script imports the exact [delayed tide](distortion.py), [phase estimates](advection.py) and [background diagnostics](river.py). Signed friction uses a forecast proxy, without an observation of bed stress. The same calendar and score code apply to all stations.
