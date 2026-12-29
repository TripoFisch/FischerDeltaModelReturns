# Reproduce the upper-river forecast study

Use an isolated copy of this directory and the adjacent [thermal-source study](../bay_thermal_source_20261229/reproduce.md). Preserve all files listed by [the ledger](receipts.json) as exact LF bytes. In a normal checkout, `python -B verify_rain.py` checks public study files with only the Python standard library. No raw gauge or weather archive is redistributed here.

To reproduce numerical outputs, use the local input archive named `tributary-rain-inputs-20261229.tar.gz` outside Git. Extract it into an empty private cache. It contains public source objects and retrieval receipts. The earlier `usgs-november.zip` from the thermal-source cache belongs alongside that earlier study's scripts. This is required for the detailed hourly timing check. Verify before use. The ledger identifies the exact Python and package versions on the research guest. Rasterio needs its GDAL GRIB driver. The repository's GEFS adapter supplies the archive URL and the precipitation byte-range parser.

From this study directory on Linux, with the isolated Python environment active, use the following commands. No network is needed for an exact replay.

```sh
export PYTHONPATH="../../../python"
export SCR=/absolute/path/to/the/private/input/cache
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_rain.py inputs
python -B freeze_rain.py
python -B basins.py
python -B training.py
python -B survey_rain.py
for phase in dev check
do
  python -B predict_rain.py "$phase"
  python -B score_rain.py "$phase"
  python -B tables_rain.py "$phase"
  python -B report_rain.py "$phase"
done
python -B event_rain.py
python -B verify_rain.py all
```

The results scripts verify future-data invariance on each pass. Files under the sealed comparison are checked again before the winter phase. The full verification also compares compressed point arrays derived in the private cache. The runtime uses assertions for validation, so leave Python optimization disabled. A different Python, zlib, GDAL, BLAS or PROJ build can change byte-level equality even for physically negligible numerical differences. Do not change the historical lock to pass the check.

## Source trail

- [USGS water data](https://api.waterdata.usgs.gov/ogcapi/v0/) provide daily discharge, individual readings limited to the morning of each nominal issue, station metadata and prior hydraulic measurements. See [USGS data licensing](https://www.usgs.gov/data-management/data-licensing).
- [NLDI](https://waterdata.usgs.gov/blog/nldi-intro/) supplies outlet polygons and main channels. [3DEP](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer) provides a local elevation grid. These are modern static support.
- [NASA Daymet](https://daymet.ornl.gov/web_services) supplied nine training pixels. [The data citation](https://doi.org/10.3334/ORNLDAAC/2129) and version accompany the records.
- [CNRFC HEFS](https://www.cnrfc.noaa.gov/ensembleHourlyProductCSV.php) and [deterministic archives](https://www.cnrfc.noaa.gov/deterministicHourlyProductCSV.php) are the external river forecasts. [NOAA GEFS](https://www.ncei.noaa.gov/products/weather-climate-models/global-ensemble-forecast) supplied individual control precipitation messages. The derived research estimates are separate from official forecasts. See [NWS use of data](https://www.weather.gov/DISCLAIMER.PHP).

The raw input receipts in the archive and study ledgers specify the actual requests, source timestamps, hashes and retrieval times. For a new collection, inspect [the source pilot](supply.py), [main requests](archive_rain.py), [basin search](basins.py), [terrain and surveys](survey_rain.py) and [weather training](training.py). The acquisition calls are intentionally separate from evaluation. They require public network access and write new retrieval records. Use a new research directory and new ledger. An identical URL is no guarantee of an identical revision. The [pre-winter commitment](before-winter.json) and original receipts should remain unchanged.

