# Bay and coastal wind handoff, 31 December 2026

**Status** — Private numerical experiment, awaiting measurements. The 06 UTC trial froze at 04:17:21 UTC, before any eligible buoy target. Its exact forecast package and delivery clocks are in [the locked manifest](weather-lock.json). Its SHA-256 digest is `83b7c89a23d05ad7a8a3d5d398821d54d76beb93b4907b03f45adc8c30615ee1`. This is a separate trial from the [earlier wind work](../bay_native_wind_20261231/README.md). Every old issue stays unchanged.

## What changed in the experiment

All three floating-object runs use the same 01:15 UTC water velocities. The control rotates WCOFS atmospheric vectors into geographic coordinates, keeps the last coastal vector beyond its horizon and has no direct Bay wind after its last sample. Only the direct wind contribution to floating objects changes. The two alternatives keep every supplied wind value. After each source ends the first alternative changes directly to GFS. The second decays the local vector offset over one three-hour GFS interval and continues the still-valid coastal wind across the 67 shared vertices. After both sources expire the common GFS field and decaying last coastal discrepancy determine the shared wind. Corrections taper to zero over four kilometres with a cosine weight.

The final Bay source sample is 1 January 2027 at 21 UTC. The coast continues to 2 January at 03 UTC. During the six-hour gap an abrupt change leaves a difference of 11.05 m/s RMS and a mean absolute bearing difference of 115.15° at shared points. The connected version leaves 0.000186 m/s RMS after storage. This continuity is imposed by construction. Even after correcting WCOFS orientation the two *supplied* winds still differ by 7.41 m/s RMS and 49.94° on the common issue window. [The field summary](vectors.json) includes maxima, speed cutoffs, counts and rounding errors.

## Why direction and height matter

[NOAA OFS FAQ, question 15](https://tidesandcurrents.noaa.gov/ofs/ofs_faq.html) defines the eastward and northward conversion for ROMS winds. The [WCOFS source metadata](https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA/WCOFS/MODELS/2026/12/30/wcofs.t03z.20261230.fields.f027.nc.das) identify ROMS/TOMS 4.2 surface winds on a rotated grid. We checked every sampled angle and geographical coordinate, compared the reported angle with the local XI-axis bearing from grid geometry and reconstructed the historical unrotated values as a provenance check. The largest angular residual in 1,276 wet cells was under 0.015°. The [Bay source metadata](https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA/SFBOFS/MODELS/2026/12/30/sfbofs.t21z.20261230.fields.f009.nc.das) already specify east and north. Neither ocean header gives a numerical wind height. Treating those atmospheric vectors as ten-metre equivalents is an assumption. The 30 December 18 UTC GFS GRIB records explicitly specify ten metres.

[NDBC measurement definitions](https://www.ndbc.noaa.gov/faq/measdes.shtml) give a clockwise bearing from true north for where the wind originates. The conversion to motion is east = −speed × sin(bearing) and north = −speed × cos(bearing). The primary speed is NDBC's derived ten-metre value. Separately compare the sensor-height readings at [46013](https://www.ndbc.noaa.gov/station_page.php?station=46013), 3.8 m, and [46026](https://www.ndbc.noaa.gov/station_page.php?station=46026), 4.1 m above site elevation. The closest coastal nodes are 1.45 km and 1.33 km from the buoys. These offsets and averaging intervals limit agreement with an instantaneous field. Wind and water currents are distinct.

## Parcel sensitivity

We traced 525 releases per branch through the existing Rust engine. Each of five release times uses 105 distinct cells, including both sides of 66 common edges and eight fixed coordinate requests. Repeated cells count once. The second shelf request coincided with one boundary triangle. Every branch uses depth-mean water, fixed direct windage of zero or one percent, no diffusion, no waves and no shore storage. The join passes parcels in both directions. The offshore and Delta ends are open exits. The [drift accounting](drift.json) preserves exits and common-support counts. A change of mesh at consecutive hours is a lower bound on crossings. Every hourly mass balance closed. One of 210 initial releases had already exited by hour 39, and the remaining 209 floating positions were identical in all three wind runs.

| Run | Released | Exited by hour 336 | At least one observed mesh change |
|---|---:|---:|---:|
| Water, zero windage | 525 | 213 | 405 |
| Repaired control | 525 | 13 | 444 |
| Direct change | 525 | 146 | 388 |
| Connected transition | 525 | 147 | 385 |

At hour 72 the connected version differs from the repaired control by a median 5.63 km among 314 remaining pairs of 315 launched. By hour 336 only 378 of 525 remain paired. Their median difference is 21.64 km. The direct and connected alternatives differ by just 93 m at the median and 16.18 km at the 90th percentile by the end. Multiple release times and unequal exits matter. The simulation cannot establish the accuracy of any branch.

The initial [AOML real-time GPS drifter search](https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/SBD_RealTime.html) found 756 usable positions in the broad latitude band and none in the regional box, with the newest data still from 30 December. [Scripps GDP positions](https://erddap.ldl.ucsd.edu/erddap/tabledap/GDP_DMP_Position.html) stopped in April in the metadata available at this check. A drogued ocean instrument requires an appropriate depth and windage treatment. No GPS score is available.

## Delayed verification

Every complete capture retains raw compressed products, digests, fetch times and source modification times when supplied. Keep all captures in sibling directories. First complete vectors are used, with later revisions separately listed. No measurement is interpolated. Exact UTC-hour pairs are primary. A separate diagnostic interpolates only the forecast components to instrument reporting times. Day two is split at the change of provider. Direction uses a common set with all speeds above 1 m/s, including persistence. Positive signed bias is clockwise. The two 03:40 UTC observations were the most recent complete vectors at the frozen 04:10 UTC collection. They stay fixed as the persistence baseline.

No changed coastal forecast can score until 2 January 04 UTC. The first 45 hours check only the unchanged ocean-provider wind at these sites. For an aggregate sign check both buoys require 233 of 291 changed hours with valid paired vectors and directions, and the full horizon must end on 14 January at 06 UTC. An improved branch must lower both vector RMS error and mean absolute angle error at both buoys. Repeat on further launch dates before any adoption.

## Reproduce

Use the model Python environment with its Rust extension, NumPy and SciPy. An offline Rust toolchain and the existing crate dependencies build the small trajectory harness outside the checkout. Run commands from the repository root. The uppercase variables in this example stand for private archived inputs and new output paths. The GFS and WCOFS archives must be the exact issues in the manifest. Do not acquire later inputs and call them a forecast.

```sh
d=tools/validation/bay_wind_holdout_20261231
export PYTHONPATH="$PWD/python:$PYTHONPATH"
python -B "$d/checks.py"
python -B "$d/freeze.py" "$CYCLE" "$WCOFS" "$GFS" "$OBS/initial" "$TRIAL" --verify
python -B "$d/observe.py" "$OBS/$UTCSTAMP"
python -B "$d/score.py" "$TRIAL" "$OBS" "$NEW_SCORE"
```

To recompute the fields and parcel sensitivity in fresh folders for comparison, use the archived source files. Never replace the original trial or its manifest. Binary hashes may also depend on the Rust toolchain and absolute build paths.

```sh
python -B "$d/build.py" "$CYCLE" "$GRID" "$WCOFS" "$GFS" "$OBS/initial" "$NEW_TRIAL"
python -B "$d/trace_wind.py" "$CYCLE" "$NEW_TRIAL" "$BUILD_DIR" "$NEW_TRIAL/drift"
```
