# Reproducing the Bay tide and current experiments

## Check the scores without a model install

Use a scratch copy of this study directory. With Python and NumPy available, run `python quickcheck.py`. It verifies the hashes of the 18 trace files and independently recalculates 363 root-mean-square errors from full precision hourly level and velocity arrays. It needs no network, current date, production services, or model package. No archive contains pickled objects.

The [receipt](receipts.json) identifies raw data, files from the repository and package versions. The [pre-transfer lock](locked.sha256) lists 41 files, including inputs to the decision and unselected development outcomes. Use `sha256sum -c locked.sha256` on a checkout with LF line endings. The locked list's own SHA-256 was `689cf202e3d0068ba3d48c83430413d9838e66338239f04790198e82a45d5774`. The additional measurement, boundary and outage tests have their own dated plans. They do not rewrite the locked comparison.

## Read the compact extracts

* `fit-inputs.npz`, `develop-inputs.npz`, `transfer-inputs.npz` store the original hourly UTC seconds in `t`, stage in metres in `raw`, unflagged stage in `obs`, predictions from NOAA in `external`, and `scatter` and `flags` separately. The level columns are Point Reyes, San Francisco, Alameda, Richmond, Redwood City, Martinez and Port Chicago. Local mean lower low water is the reference at each site. Every missing measurement stays absent.
* A current array such as `s10010` has six columns. They give seconds since the Unix epoch, east and north measured speeds in m/s, the corresponding published prediction, and an indicator for compatible vertical support. See the [meter inventory](transfer-support.json). Second-bin tests use a suffix of `_b2`.
* Each `*-levels.npz` records launch seconds in `t` and arrays for the original, primary and secondary fits in `control`, `long` and `secondary`. The second axis is forecast hours 1–336. The three-day calendar starts April 2 at 09 UTC. Daily supplemental December starts on the transfer file are retained for archive comparisons only.
* In `develop-s*.npz` and `transfer-s*.npz`, `indices` points into the matching current array of the input file. A negative index means the target is absent. Each valid observation occupies its actual hour interval. Its original minute is preserved. `control`, `mixed` and `quadratic` contain east and north in that order.
* [Dated forecasts](forecasts.npz) retain all seven water levels for hour 0 through hour 48 in ten SFBOFS station files, with issue seconds and archive posting seconds. The reference surface differs from the tide gauges. Use the clock and centering rules in [the comparison](archive.md). An observed mean removed during scoring is never used for initialization.

## Replay all mechanisms

The full replay writes files. Use a separate checkout or copy, preserve the original receipts and use a fresh scratch directory. The source was Sturgeon 2.1.3 at `d4fb95ab`. Use its Python environment with the versions in the receipt. UTide 0.3.1 used the wheel with SHA-256 `e9d65223bf47b355ceecb691202b3b47a4a0c4289fd11659613ecc321b10b61e`. No change to production dependencies is necessary.

```bash
# Run from a clean repository root using the research environment.
export ROOT="$PWD"
export ST="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONPATH="$ROOT/python:$ROOT/tools/validation/bay_strait_20261229:${PYTHONPATH:-}"
mkdir -p "$ST/raw"
cd tools/validation/bay_strait_20261229
```

For a historical repeat, restore the archived NOAA responses and their .stamp files under `$ST/raw`. The 16 large NetCDF files have public source addresses and hashes, with only the required station excerpts checked in. A fresh online collection can produce revisions. Run the following only for a fresh reconstruction in a different copy. Observe service limits and check every replacement against the original receipt. An unavailable response is missing evidence. A mismatch is a new input version.

```bash
python collect_strait.py baseline
python collect_strait.py overview
python forecast_schema.py
python cycle.py fetch
```

The metadata inventory and shoreline geometry read the first available named station file. The analysis did not use its values to choose a method. The archive collection is separate from scoring. Restore the geometry files under `regions/sf-bay-delta` before running the following.

```bash
python shore.py
python support_strait.py fit develop
for phase in develop transfer
do
  if [ "$phase" = transfer ]
  then
    # With a historical snapshot, skip this one online step.
    python collect_strait.py transfer
    python support_strait.py transfer
  fi
  python forecast_strait.py "$phase"
  python score_strait.py "$phase"
  python orbit.py "$phase"
  python meter.py "$phase"
  python coupled.py "$phase"
  python gates.py "$phase"
  python margins.py "$phase"
  python outage.py "$phase"
  python boundary.py "$phase"
done
python cycle.py score
python receipts.py
python quickcheck.py
python -m pytest -q tests_strait.py margins.py
```

Replaying now is a retrospective reproduction. In the original sequence the development evidence, first fifteen plans and numerical code were locked before transfer errors were available. The primary water and current comparisons and additional alternatives are listed in [the transfer record](strait-transfer-plan.md). The six short San Francisco outage queries have their original URLs under `9414290-check-1` through `9414290-check-6` in the receipt. They verify a gap and never supply model inputs. The core tests are listed in [checks.txt](checks.txt). Repeated errors in overlapping forecast windows share observations. A 15-day subset and launch deletions help separate repeated exposure from independent support.


The [supplementary guide](supplement.md) covers NOAA, USGS and DWR source credits, the local archive hashes and independent checks for later pressure, cross-section, hydraulic and current experiments.
