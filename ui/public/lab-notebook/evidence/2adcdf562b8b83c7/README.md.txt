# Forecast sunlight for seven Delta heat replays

This study checks the source and timing of incoming sunlight for seven previously opened historical starts. The weather values are single-run forecasts. No station observation was substituted for a forecast. The input checks do not score the water model or establish historical use of any weather series in production.

## Input contract

The private driver is a JSON object keyed by month and day, for example `09-18`. Each entry contains the Delta issue time `origin`, GFS initialization time `cycle` and 336 consecutive hourly `points`. Each point contains the inclusive start `from_s`, exclusive end `t` and preceding-hour mean surface irradiance `shortwave_wm2`. All clocks are Unix seconds in UTC. The first interval starts at issue and the last ends 336 hours later. [The public receipt](driver.json) pins its SHA-256, source URLs, units, coverage and sample tests.

Use positive incoming shortwave irradiance on a horizontal surface, in watts per square metre. This is incident energy before reflection by the water. It excludes thermal radiation from the sky, radiation leaving the water, and other heat exchanges. Integrate by multiplying each mean by its actual overlap with a time step in seconds. This gives joules per square metre. An additional cloud adjustment of the same shortwave component would count cloud attenuation again.

## Source and publication

Use [the first six cases](../delta_sky_runs_20261230/driver.json) and [the additional September case](../delta_sky_extra_20261230/driver.json). The [NWS MTR 116,114 cell](https://api.weather.gov/gridpoints/MTR/116,114) defines the requested centre at 38.10515 N, 121.6032 W. The forecast service returned the same Gaussian grid point as the prior experiments, 38.132126 N, 121.640625 W. This is about 4.4 km from the target and represents a wider area.

Credit [Open-Meteo](https://open-meteo.com/en/terms) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), based on NOAA GFS. [Single Runs](https://open-meteo.com/en/docs/single-runs-api) requests explicitly select `gfs_global`, date and hour, nearest cell, UTC and no elevation correction. The service reports [shortwave radiation as a preceding-hour mean](https://open-meteo.com/en/docs/gfs-api). The original point extracts were retrieved on 30 December 2026 from 07:22:49 through 07:23:00 UTC by cache write times.

The [NOAA GFS archive](https://registry.opendata.aws/noaa-gfs-bdp-pds/) timestamps establish publication of the underlying forecasts. They cannot prove availability of the processed point series at issue. We required both the native surface product and atmospheric 0.25 degree product, with their indexes, from forecast hour 1 through 348 at the native cadence. Only the native surface product is used for the independent radiation comparison. The earlier listing stopped at hour 342. The first attempt correctly stopped at missing hour 345. Additional listing pages supplied the next two three-hour marks needed to bracket the late extraction. All 5,488 object timestamps were at or after initialization and before issue.

| Delta issue, 2026 UTC | GFS cycle, same day UTC | Smallest publication margin | 14-day incident energy in MJ/m² |
| --- | --- | ---: | ---: |
| Aug 19, 08 | 00 | 9,502 s | 345.09 |
| Sep 03, 08 | 00 | 10,129 s | 321.39 |
| Sep 18, 08 | 00 | 9,497 s | 279.80 |
| Oct 03, 08 | 00 | 9,318 s | 240.64 |
| Oct 18, 08 | 00 | 10,217 s | 190.65 |
| Nov 02, 08 | 00 | 10,065 s | 156.23 |
| Nov 19, 12 | 06 | 3,054 s | 102.46 |

## What timing was verified

- NOAA surface files are hourly through **model hour 120**, then three-hourly. The corresponding transition occurs 112 hours after issue for the six 08 UTC starts and 114 hours after the noon start. The receipt fields `native_hourly` and `native_three_hour` count output hours by the cadence of their underlying source. Of 2,352 hourly intervals, 1,566 use the provider's interpolation after hour 120. The heat inputs retain the provider's hourly shape, with no extra shift or interpolation.
- The inventory contains instantaneous and averaged surface fields and additional fields at the top of the atmosphere. Select only the averaged surface DSWRF record. Match the forecast reference, exact averaging window, ETag and range. Use the Gaussian latitude from the Legendre root at row 442 and longitude at column 2034. The [binary checks](verify.py) confirm the actual averaging process, zero missing values, start, duration and ending clocks using [NOAA GRIB2 template 4.8](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_temp4-8.shtml) and [processing table 4.10](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_table4-10.shtml).
- All 16 sampled six-hour means agreed within 0.400 W/m². This tests extraction fidelity. It says nothing about how sunny it really was. The [within-block check](intervals/checked.json) uses two additional partial averages from the same cycle. For a final interval of d hours, subtract the earlier mean multiplied by 6 minus d from the full six-hour energy in Wh/m² and divide by d. The result checks one hour on 18 September and a three-hour mean on 1 October. The latter cannot validate how the energy was divided among its three hours.
- The [longwave check](longwave.json) verified two NOAA surface DLWRF averages only. Both compact point requests for the tested variable names returned HTTP 400. A complete native extraction was outside this bounded data request. No complete downward longwave series was established. No estimate of longwave was inserted.

## Reproduction

Use standard Python with assertions, [pinned dependency versions](verified.json) and a private cache outside the repository. The original 0.25 degree and surface listings were reused from the preceding private study caches. The other data come from public services. Some metadata can change on a new request, so exact hashes require the original files. Use a disposable checkout for a fresh collection. Keep raw fields, requests, and the point driver in the private cache.

```sh
set -eu
D=tools/validation/delta_sky_radiation_20261230
mkdir -p "$CACHE"
python "$D/collect.py" "$CACHE"
python "$D/longwave.py" "$CACHE" fetch
python "$D/intervals/check.py" "$CACHE" fetch
```

Disconnect networking before running the following checks. The verifier repeats the driver and longwave extraction in temporary scratch using the original source files. It independently checks source intervals, the energy integrals and deliberate unit, timing, publication and energy failures. The within-block script repeats the additional test without changing any original driver content.

```sh
python "$D/driver.py" "$CACHE"
python "$D/verify.py" "$CACHE"
python "$D/intervals/check.py" "$CACHE"
```
