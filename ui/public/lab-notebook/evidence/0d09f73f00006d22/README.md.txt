# September weather driver

On the private guest, the 18 September heat input matched [its recorded SHA-256 and issue](../delta_bed_heat_20261230/september.json). [The earlier September replay](../../../docs/lab-notebook/entries/delta-mud-september-20261229.json) identifies this period as previously studied. This check uses no new hydrology or gauge data.

The [NOAA GFS archive](https://registry.opendata.aws/noaa-gfs-bdp-pds/) supplies data and index receipts for both product grids. The [NWS MTR 116,114 polygon](https://api.weather.gov/gridpoints/MTR/116,114) supplies geography only. Compact forecasts come from [Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api), based on NOAA GFS. Credit [Open-Meteo](https://open-meteo.com/en/terms) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The central point response was retrieved on 30 December 2026 at 06:56:30 UTC by cache write time.

## What the clock supports

Use the 18 September 2026 00 UTC run for the 08 UTC issue. The last required source or index was available by 05:07:23 UTC in the public archive. Every retained timestamp is a native GFS forecast hour. The first is 18 September at 09 UTC and the last is 2 October at 06 UTC. Hour 1 through hour 334 after issue are covered at three-hour spacing. No endpoint filling or interpolation is applied here. The archived model receipt alone cannot establish when a processed point would have been accessible.

The [six-run guide](../delta_sky_runs_20261230/README.md) describes model selection, the Gaussian surface point at 38.132126 N and 121.640625 W, coordinate offsets, units, wind and humidity calculations and cloud interval handling. The driver stores air temperature and dew point in °C, speed in m/s, total cloud fraction and Unix timestamps. Both independent cloud checks had clear skies. This case cannot distinguish different cloud averaging intervals.

## Reproduction

Use the unchanged [source hashes and dependencies](../delta_sky_runs_20261230/verified.json), standard Python with assertions and an absolute private CACHE path outside the checkout. The earlier scripts are reused in a fresh process with only the issue list and summary destination changed. For exact verification run only verify.py on the original cache, offline. Fresh collection may change request metadata and listing digests. For a fresh comparison use a separate checkout with a new empty output directory containing just this study's Python files and its plan.

```sh
D=tools/validation/delta_sky_extra_20261230
python "$D/extract.py" "$CACHE"
```

Disconnect networking before verification. No station store is needed.

```sh
python "$D/verify.py" "$CACHE"
```

The public [driver receipt](driver.json) has an overall digest and clock support. The private driver in CACHE has one key, 09-18. The verifier replays all six summaries, checks all 448 NOAA data and index entries and independently reconstructs each of the 112 output rows from its source. See [verification receipts](verified.json).
