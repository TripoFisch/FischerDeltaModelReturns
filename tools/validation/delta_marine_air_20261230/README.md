# Delta weather station tests

Two registered retrospective experiments use only seven open starts. [Marine air](plan.md) tests a weather field driven by wind. Its [source clarification](source-note.md) addresses two stations sharing one forecast grid cell. [The observation join](join.md) asks what happens when Sturgeon compares an observation and a forecast at different times. No water temperature, shoreline, biology or operational result is implied.

## Verify the saved scores

Run from the project root with Python 3.11 or newer, assertions enabled and the sibling studies available. The two summary checks use only the standard library. They compare against source receipts and recompute full-period, lead, station, coverage and decision summaries. Sensor data and private forecast arrays are required to reconstruct the original errors.

```sh
K=tools/validation/delta_marine_air_20261230
python "$K/audit.py"
python "$K/join_report.py"
```

[The marine scores](summary.json) use a 30-minute observation window under key `1800`. Key `900` is the 15-minute sensitivity. [The timing scores](join-summary.json) use the same arrangement. The [station weather table](scores.json) and [separate timing table](join-scores.json) retain the individual counts, mean signed errors, absolute errors and root mean square errors. Positive bias means the forecast was too high.

### Marine air

For air and dew point, errors are in °C. Cloud is a fraction from 0 to 1. Wind speed and the signed eastward component are in m/s. Use one RMS error per site, equal weight per site in a start and equal weight per start. Each band independently requires at least half the possible observations for a station. The counts for shorter bands can therefore sum to a different number from the full window. In the atmospheric contrast check we first subtract the mean across reporting stations at each time, using the same stations for predictions and observations. Require at least two stations and at least half of the band's times. Average the within-start RMS contrast errors across qualifying starts.

| Code | What changed |
| --- | --- |
| center | Raw GFS at the earlier central grid point |
| site | Raw GFS nearest each weather station |
| L | Earlier regional meteorology with forecast air and a local repeating humidity and cloud cycle |
| I | L with the station's prior seven-day clock-hour difference from the mean of all supported station patterns |
| G | L with the spatial difference among forecast sites at the target hour |
| M | Blend I and G differences by eastward wind travel, the main experiment |
| U | Repeat M with equal weight for each distinct forecast cell |
| B | Fixed equal blend of I and G differences |
| hold | Most recent reading in the preceding 90 minutes, used only for matched comparisons |

The raw forecasts use no station observations to adjust the weather. For the other calculations, use a [weekly pattern](../delta_west_air_20261230/README.md) from earlier observations, ending at issue. At a measured station with support, inverse-square weighting tends to that station's value. Without the required history use no local contrast. Limit corrected dew point to the air temperature and cloud amount to physical bounds. Rush Ranch does not supply cloud. Its native GFS forecast occupies the same cell as Travis. The station observations remain separate.

Use the central forecast wind in the preceding six hours and three model steps to integrate eastward travel. For wind from angle θ, the eastward component is −speed × sin(θ). Apply half weight to the endpoints and multiply by the three-hour time step. Divide net eastward travel by the approximately 70 km station span at mean latitude. Truncate the resulting fraction to [0,1]. The implied replacement fraction describes a hypothesis. It does not trace a measured marine front. For station wind checks, combine only simultaneous speed and direction reports from the same source. Meteorological angle is measured from north. Very light winds and near-meridional directions make binary wind sign agreement uncertain.

### Observation timing

The [follow-up](join.md) changes one atmospheric input at a time. Wind does not enter the air forecast correction, and air does not enter the wind correction. The comparison isolates these two inputs before any atmospheric exchange calculation.

| Name | How to join a reading to the central forecast |
| --- | --- |
| current | Start with the observed value minus the first positive-lead forecast, taper that adjustment to zero at hour 24 |
| raw | No correction |
| short | Same as current, ending at hour 6 |
| aligned | Subtract the forecast valid at issue and taper the difference over 24 hours |
| I and Iraw | Keep the pre-issue spatial air differences with and without the current central adjustment |
| site | Direct nearest-cell forecast from the same GFS run |

The [independent anchor check](join-anchors.json) compares central GFS model hours 6 and 9 with the earlier single-point download. Interpolate linearly in time to the issue at model hour 8 or use model hour 6 directly for November 19. Require the original correction to reproduce the earlier scores. Every central correction is exactly zero from hour 24 onward. Scoring uses native targets and does not test interpolation within the first interval. The shorter and aligned alternatives are predeclared follow-ups. Removing the correction was the primary trial.

## Sources, availability and limitations

Credit [Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for extracts of [NOAA GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/). Coordinates, requests and hashes are in [sources.json](sources.json). Forecast data were transformed into timed differences, derived winds and errors. Downloads on December 30, 2026 do not prove that Sturgeon had the point extractions at each issue. Use the same six historical runs and [the separate September 18 run](../delta_sky_extra_20261230/README.md), matching the [earlier forecast archive](../delta_sky_runs_20261230/README.md).

Each run uses 112 native targets spaced by three hours, from GFS hour 9 through 342. Forecast lead is 1 to 334 hours except on November 19, when it spans 3 to 336 hours. This is weather verification only. The final water run ended sooner. Check the original central receipt, all prior available site values, surface files and indices for hours 3 through 342 and four earlier NOAA wind samples. Source object publication predates issue. Independent component agreement was checked at four times, not every grid value.

Airport observations come from GHCNh and NWS, with one value per site, field and timestamp. A valid NWS duplicate supersedes a valid GHCNh value. NDBC supplies Rush Ranch. Reject flags, wrong units and unsupported ranges. Use the median in the matching window at each native forecast time. Windows cannot overlap. There is no observation interpolation or replacement from a later forecast. At full-period support Rush Ranch qualifies on three starts. Earlier physical measurements may have been retrieved long after the issue. [Frozen weather receipts](forecasts.json) and [timing receipts](join-frozen.json) distinguish the time of observation from proof of retrieval. The holding scores are retrospective.

## Reconstruct with private inputs

Use revision `8ed2f63ad` with this study directory. The project environment requires NumPy, SciPy, the installed solver bindings and access to the preceding validation modules. Follow [the earlier station study](../delta_west_air_20261230/README.md) for W, X, PKG and REF. M is a new private directory. Never replace earlier evidence. Use only trusted archives. For an exact replay retain the original seven compact response files named by month and day and ending in `-gfs.json`. New downloads can differ in API timing metadata. Use the network only in the isolated first step with public inputs. Skip it if replaying existing extracts.

```sh
K=tools/validation/delta_marine_air_20261230
mkdir -p "$M"
python -I "$K/fetch.py" "$M"
```

Disable network access before the following commands.

```sh
set -eu
V="$PWD/tools/validation"
K="$V/delta_marine_air_20261230"
export PYTHONPATH="$V/delta_west_air_20261230:$PWD/python:$V/delta_thermal_memory_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$K/checks.py" -v
python "$K/sources.py" "$X" "$M"
python "$K/freeze.py" "$W" "$X" "$PKG/gauges.sqlite" "$M"
python "$K/verify.py" "$M" "$REF"
python "$K/join_checks.py" -v
python "$K/join_checks.py" "$X" "$M" > "$M/join-anchors.json"
python "$K/join.py" freeze "$W" "$X" "$M" "$PKG/gauges.sqlite"
python "$K/join.py" score "$M" "$REF"
for f in sources forecasts scores summary join-anchors join-frozen join-scores join-summary
do
    cmp "$M/$f.json" "$K/$f.json"
done
```

The source and forecast steps do not read the verification database. Scoring verifies the frozen forecast hashes before pairing observations. The join calculations additionally require matching earlier marine-study receipts. Never include the private databases or solver packets in the public notebook.
