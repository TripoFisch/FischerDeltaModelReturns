# Six weather forecasts for the Delta heat experiments

This private replay uses individual forecasts for the six open 2026 development issues. The local NWS archive failed its historical issue check in [the original study](../delta_heat_weather_20261230/). The NWS [MTR 116,114 grid](https://api.weather.gov/gridpoints/MTR/116,114) supplies location only. No station observation enters the weather driver. A replay here cannot establish that the point values were ingested by Sturgeon at issue time or that a water forecast improved.

## Timing and lineage

Every time below is UTC. Select the latest six-hourly GFS cycle starting at least six hours before issue. Check actual publication independently. The [NOAA GFS archive](https://registry.opendata.aws/noaa-gfs-bdp-pds/) gives object modification times for the data and its index. Each required object must predate the Sturgeon issue. The first survey checked atmospheric 0.25 degree files, then the native surface product supplied the closer grid match. Both sets of receipts are required. The latest receipt at any retained target and the actual support appear in [driver.json](driver.json).

| Issue date | Issue hour | GFS initialization hour | Latest NOAA receipt | Forecast hours after issue |
| --- | --- | --- | --- | --- |
| Aug 19 | 08 | 00 | 05:21:38 | 1 to 334 |
| Sep 03 | 08 | 00 | 05:08:32 | 1 to 334 |
| Oct 03 | 08 | 00 | 05:21:23 | 1 to 334 |
| Oct 18 | 08 | 00 | 05:09:43 | 1 to 334 |
| Nov 02 | 08 | 00 | 05:12:15 | 1 to 334 |
| Nov 19 | 12 | 06 | 11:09:06 | 3 to 336 |

[Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api) supplied compact point forecasts. Credit [Open-Meteo](https://open-meteo.com/en/terms) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), based on NOAA GFS. Central extracts were retrieved on 30 December 2026 at 06:34:02 to 06:34:12 UTC by cache write times. Original forecasts were generated months earlier. [Requests and hashes](points.json) pin the run, UTC clock, gfs_global, nearest cell and disabled elevation adjustment. The 343 hourly entries start at the selected cycle. Retain only native three-hour marks from model hours 9 to 342 inclusive. This skips interpolated hours after model hour 120. No interpolation or extrapolation here. Consumers must specify their own handling of missing endpoints.

Target centre 38.10515 N, 121.6032 W. Served cell 38.132126 N, 121.640625 W lies about 4.4 km away. Its centre matches row 442 and column 2034 of the 1536 by 3072 Gaussian surface grid. The first pressure-grid test gave 31.78 °C where the point service gave 29.6 °C. That mismatch led to a second test against the native surface product. Use ETag-conditional byte ranges to verify selected GRIB2 fields, level, reference and valid times. Only a sample of points has this independent check. Object timestamps do not date subsequent point processing.

The private driver is keyed by month-day with origin, cycle and points. Time t is Unix seconds UTC. Temperatures and dew points at 2 m are °C, wind speed at 10 m is m/s and cloud is a fraction after division by 100. Pressure is absent. For two component checks derive speed from the horizontal wind vector and dew point from specific humidity q in kg/kg and pressure P in hPa using [NWS methods](https://www.weather.gov/media/owp/operations/aorc_v1_1_methods.pdf#page=22). Use e = qP / (0.622 + 0.378q), L = ln(e / 6.112), Td = 243.5L / (17.67 − L). Cloud looks like the last interval ending at the indicated hour. For an interval of length s ending at a six-hour boundary, subtract the prior partial total from the full total and divide by s. Only one early one-hour and one late three-hour interval were checked.

## Independent verification

Use only the approved origins in the [open issue set](../delta_quality_paths_20261230/wired.json). The reference archive is opened read-only solely for verification. Match six-hourly forecast targets to [configured stations](../../../regions/sf-bay-delta/dsm2.toml). At shared airport timestamps prefer NWS over GHCNh. Average readings within 30 minutes per station, then average at least two stations equally. Rush Ranch lacks cloud data. A gauge at the cell itself is unavailable. Point total cloud and airport observations have different temporal and vertical support. Signed error is forecast minus observed. The paired comparison scores three airports individually against both point choices on shared readings. The hold control additionally requires issue-store proof of retrieval within the issue cutoff. No fill from the reference archive is permitted.

## Replay

Use a disposable checkout for fresh collection. Scripts write their own receipts. Use unoptimized Python, the dependencies listed in [verified.json](verified.json), a private CACHE directory and separate read-only ISSUE and REF SQLite files. Fetch only public products in the first phase. Disconnect networking before using the stores.

```sh
set -eu
D=tools/validation/delta_sky_runs_20261230
mkdir -p "$CACHE"
for name in availability single native components cloud driver sites
do
    python "$D/$name.py" "$CACHE"
done
```

```sh
python "$D/truth.py" "$CACHE" "$REF"
python "$D/hold.py" "$CACHE" "$ISSUE" "$REF"
python "$D/paired.py" "$CACHE" "$REF"
python "$D/verify.py" "$CACHE" "$ISSUE" "$REF"
```

For exact reproduction run just verify.py offline using the original cache and stores. API timing metadata and listing pagination can change on a new request. The verification script checks ten result files and three deliberately invalid inputs. The study folder contains only code, plans, summaries and receipts. The driver itself stays private.
