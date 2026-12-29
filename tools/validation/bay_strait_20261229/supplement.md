# Replaying the pressure, geometry and meter studies

Use a disposable copy of this study with the [original environment](reproduce.md) and the [original data receipts](receipts.json). The [supplementary receipt](supplement.json) records a further 88 public observation responses, 28 unavailable federal windows, 1,860 weather indexes or bounded field extracts and the source hashes for geometry and the native solver. Keep earlier studies and production data unchanged.

This work uses [NOAA CO-OPS](https://www.tidesandcurrents.noaa.gov/disclaimers.html) observations and predictions, [GEFS](https://registry.opendata.aws/noaa-gefs/), [California DWR](https://cdec.water.ca.gov/) and [USGS](https://waterdata.usgs.gov/) records. Derived research calculations and interpretations are ours. Source credit and spatial support for the surveyed bed and coastline are in [the map review](survey.md) and [station inventory](shore.md). These results have no agency endorsement or navigational use.

## Input checks

* The two historical research archives are local research material. Public result tables are in this directory. The compressed archive named `strait-observations.tar.gz` contains the study’s raw station data and metadata, including the exact missing-window records. Restore to the scratch directory named by `ST`. The archive excludes large netCDF binaries. The station excerpts for the 48-hour comparison are [available directly](forecasts.npz). The compressed archive's SHA-256 is `4a57b0578fd58bc66fd9040c69393d548b7a65c785d009260292e82e85d81047`.
* The compact station and route archive `strait-traces.tar.gz` contains the pre-formatting numerical traces for the pressure-weight, corridor, terrain, inland and pier studies, including each simulated start. SHA-256 is `20197f4b63d2e351fc60f3fef14eb79b006e43fa173e45ea502221238ae9010a`. For an optional trace comparison unpack it in a separate directory. The seasonal `pier-*` files retain the exact meter offset in seconds from issue. The `response-*` arrays have columns for the two surface elevations and section speed. Their row 320 is issue time. The final comparison files hold measurements, published references and the earlier-only projections. No raw agency response archive or solver workspace is checked into Git.
* A fresh archive can be collected from the two receipt files. Preserve the `name` and verify the SHA-256 for each available response. Write the body as `$ST/raw/<name>` and the receipt object as its `.stamp` sidecar. For unavailable windows preserve a `.unavailable` marker with the recorded error. Do not replay the failed or throttled requests to repair these historical tests. A source revision creates a new experiment. The two weather locations and their times are recorded in 25 files named `weather-YYYYMMDD.json`.
* Use an isolated `$ST/pressure` directory for the archived GEFS ranges. Each range is half open. A null end requests through the last byte. Store each successful receipt object as `<name>.json` beside the range binary. The [collector](atmos.py) checks requests, original reference and valid times, grid points and native units. Use `python atmos.py 202` and `python atmos.py repeat` only in a scratch reconstruction when fetching or rechecking the selected weather data. The independent shelf-wave calculation reads the bounded wind messages directly. The remaining weather score scripts consume the decoded forecasts. A new collection cannot establish historical first availability of earlier gauge reports.
* The [survey input](../scorecard_20261225/second/inputs.json) is the previously archived `checks-data/survey.pmtiles` copied to `$ST/survey.pmtiles`. Its SHA-256 is `170daac4e68ea17b2e9e4871c5ea83da6a18e589a5c546222fd95d7ab3464766`. Set `RESEARCH` to the absolute parent of a scratch `input` directory with `dem.zip` containing the [DWR Delta 10 m DEM](survey.md). The PMTiles reader used version 3.8.2. Use the Python build of the repository’s native `fdmr_py` extension and the same single-threaded settings. No terrain acquisition is necessary to inspect [the extracted profiles](transects.npz). The unsuccessful `static_bed.py` experiment supplied no data and is not a prerequisite.
* If restoring selected sources anew, the historical monthly barometer collection and DWR archives can also be regenerated in a separate copy with `python reliability.py collect`, `python river_dwr.py collect` and `python inland.py collect`. The federal script in the replay below is strictly in its cached mode. It rejects an absent snapshot.

## Score and compare offline

After the [original replays](reproduce.md), restore the additional raw responses and the terrain files. Run these commands from the copied study directory. The weather files in the study contain the original decoded pairs. Use the original receipts to detect revised or incomplete inputs before proceeding.

```bash
sha256sum --check --quiet locked.sha256
python quickcheck.py
python supplement.py
python river.py
python river_dwr.py
python barometer.py
python repeat_pressure.py
python reliability.py
python shelf_wave.py
python sections.py
python corridor.py
python corridor.py dwr-fixed
python corridor.py dwr-daylight
python bed.py
python sequence.py
python inland.py
python pier.py
python response.py
python operators.py
python shoal.py
python projection.py
python -m pytest -q tests_strait.py margins.py barometer.py repeat_pressure.py \
    reliability.py shelf_wave.py head_current.py operators.py projection.py
```

[The numerical checks](supplement-checks.txt) include a fresh run of the original transfer verification. A separate archive hash is meaningful only for the original compressed file. The public JSON reports and their numerical contents can be compared directly. The survey script writes its image to `$ST/survey.png`, stored here as [sections.png](sections.png).

The [atmospheric](weather.md), [hydraulic](corridor.md), [bed geometry](bed.md), [pier](pier.md) and [two-component velocity](projection.md) reports distinguish matching times, station support and separate test calendars. The atmosphere and geometry follow-ups used periods that were already examined. They cannot independently confirm deployment skill. The original [pre-transfer lock](locked.sha256) covers the earlier research only.

## Additional vector evidence

The separately stored `strait-meter-traces.tar.gz` retains both components for [the three-day vector tests](projection.md) and the 35 hydraulic outputs at the two sections. Its SHA-256 is `9793dd16a34e9f46fae23a7247b89d504625962edc00838a1548668346f1b8da`. The `shoal-YYYYMMDD.npz` files hold level and section velocity every 15 minutes from 80 hours before issue. In the three `shoal` and two `waves` comparison archives the first index selects launch, the second forecast hour and the final index east then north. A key such as `5_s08010_b2_rate` denotes a five-hour input restriction, Southampton Shoal bin 2 and a velocity-plus-derivative prediction. The exact native meter minute can be recovered from the [original extracts](reproduce.md).
