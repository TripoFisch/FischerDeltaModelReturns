# Reproducing the downstream comparison

The public copy contains code, plans, scores and receipt digests. Run `python -B verify_route.py` with the standard library to check the public files. The local public-input archives are separate from Git. Preserve LF line endings and use exact dependency versions from [the ledger](receipts.json) for byte-level reproduction. Leave Python assertions enabled.

Use the following setup for a full replay.

1. Use an isolated checkout with the [upper study](../bay_thermal_source_20261229/reproduce.md) and [rain study](../bay_tributary_rain_20261229/reproduce.md) alongside this folder. Restore the earlier thermal input file `usgs-november.zip` next to its earlier scripts. Verify the rain ledger first.
2. Unpack `tributary-rain-inputs-20261229.tar.gz` and `tributary-route-inputs-20261229.tar.gz` in two different empty private directories. Do not merge them. No forecast or observation provider is contacted on an exact replay.
3. Run the following from this study directory in the research environment. The previous reader is rebound to the new calendar and metadata in scoped in-process contexts. The earlier repository files stay unchanged.

```sh
export PYTHONPATH="$PWD:$PWD/../bay_tributary_rain_20261229:$PWD/../../../python"
export RAINCACHE=/private/cache/from-the-rain-study
export SCR=/private/cache/from-the-route-study
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B verify_route.py inputs
python -B lock_route.py
python -B fit_route.py
python -B late_rain.py
python -B revisions.py
for group in fit dev check test
do
  python -B route_gauges.py "$group"
done
for group in dev check test
do
  python -B evaluate_route.py "$group"
done
python -B route_tables.py
python -B recovery.py
python -B support_tables.py
python -B release_check.py
python -B verify_route.py all
```

The locked forecast code never imports [the independent rain diagnostic](late_rain.py). Both the [pre-transfer script hashes](before-route.json) and the [earlier study receipts](../bay_tributary_rain_20261229/receipts.json) are checked before the supplemental run. The supplemental support fallback was registered separately after seeing gaps. It neither modifies the locked files nor overwrites the original scores. The final verification includes the private compressed prediction matrices, which can be sensitive to Python, NumPy, BLAS, zlib, GDAL and other package versions.

## Public inputs

[NOAA forecast source details](../bay_tributary_rain_20261229/reproduce.md) describe the CNRFC and GEFS archives and [NWS use of data](https://www.weather.gov/DISCLAIMER.PHP). [Daymet V4 R1](https://doi.org/10.3334/ORNLDAAC/2129), Thornton and colleagues, ORNL DAAC, supplies research precipitation and temperature. [California's CDEC](https://cdec.water.ca.gov/) provides hourly, event and daily discharge. [DWR use conditions](https://water.ca.gov/Conditions-of-Use) apply to its data. Input links, metadata, source timings and checksums are retained. The research outputs are independent of the official suppliers.

For a new acquisition inspect [the archive adapter](route_inputs.py), [gauge collection](route_gauges.py), [revision calculation](revisions.py), [supplemental recovery](recovery.py) and [later-weather calculation](late_rain.py) in a new research directory. A later download can differ from these revisions and cannot recreate the original acquisition chronology. Do not rerun the lock command or regenerate historical receipts for an exact replay.

