# Wind, evaporation and Delta water temperature

The [experiment](plan.md) asks whether geographically varying wind can explain opposite temperature errors in the western and inland Delta. It uses seven existing development periods. This is a retrospective test of a mechanism. It does not measure the skill of a published forecast.

## Independent checks

From the project root run the public checks with assertions enabled.

```sh
H=tools/validation/delta_heat_regions_20261230
python -I "$H/review.py"
```

The [comparison](results.json) contains the observed wind scores, water temperature scores, controlled heat differences and decision checks.

- `wind` and `wind_summary` hold station and group scores for speed in m/s. `site` means the raw forecast at the nearest grid cell. `hold` uses the preceding observation where available. Comparisons with holding require the row called `with_hold`.
- `water` holds water errors in °C. `lead` uses every supported measurement. `common` limits all methods to the same measurements as holding. `issues` retains the individual station counts, errors, budgets and input checks. Positive bias means the predicted value was higher than the observation.
- `heat` uses all common solver times through the weather cutoff, independent of how many measurements the station reported. Entries labeled `latent`, `sensible` and `net` are mean changes in surface heating in W/m². Positive means more heat into the water. `speed` is wind change, `water` is the simulated water temperature change and `abs_water` its mean absolute magnitude. The diagnostic contrasts labeled `aligned` and `raw_wind` compare the previous air timing and wind join runs with L, all without a thermometer restart.
- `summary` gives the western and inland scores, outcomes and local power comparisons. Western sites are Mallard Island, Rio Vista and Beldon Landing. Inland sites are Holland Cut, Old River at Highway 4 and Turner Cut. These groups are used only after calculation. Each station contributes equally within each date, followed by equal weighting across dates.

## Archive and weather footprint

This study uses the [verified marine forecast extracts](../delta_marine_air_20261230/README.md) from [Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api), based on NOAA GFS, with attribution under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Forecast winds were transformed into fields and paired scores. All seven forecasts use the original archived cycles and native time support. Publication checks and component samples are in the [source receipts](../delta_marine_air_20261230/sources.json). The measured winds use the NWS, GHCNh and NDBC station series with duplicate, range, unit, flag and clock checks from the [weather timing comparison](../delta_marine_air_20261230/join.md).

Use the native coordinates returned by the archived forecast service, including the central forecast cell. The Travis and Rush Ranch extractions share a cell. Their observations remain separate. Inverse squared distance weights are evaluated at the half-length point of each [DWR historical centerline](../delta_spatial_air_20261230/README.md). The distance calculation uses the survey projection NAD83 UTM zone 10N. The two Cosumnes extensions beyond the state map retain the regional wind. No observed wind, air temperature or water temperature after issue is used to forecast conditions.

For the four distinct cells let the weights sum to one. Atmospheric calculations use the original L weather, including its humidity, clouds, radiation, pressure, forecast air, full wind transition and source water temperatures. The comparison alters only wind in the two surface heat laws.

| Method | Spatial wind speed |
| --- | --- |
| L | Original regional wind control |
| V | Magnitude of the weighted mean wind vector |
| S | Weighted mean of the individual speeds |
| Q | Square root of the weighted mean of squared speeds |

At each native mark subtract the original central forecast speed from the spatial estimate. Interpolate this difference from zero at issue, add it to L at five-minute solver times and prevent negative speed. All fields remain identical through issue. The solver can step past the last native mark, retaining the last wind difference for the unscored tail. The wind and water scores stop at their own verified ends. No atmospheric term enters a prescribed river or drainage input through this change.

The magnitude approach can represent cancellation at coarse resolution. The other two preserve local exposure in different ways. The squared-speed method preserves the wind-dependent quadratic term for identical atmospheric and water conditions before the common transition offset. None of the three estimates resolves sheltering by structures, vegetation or islands. Weather instruments and winds acting on an exposed water surface can differ.

## Surface heat and downstream propagation

At each quarter hour, calculate wind effects using the L channel volume-mean temperature, keeping the other terms fixed. The empirical exchange law has a quadratic wind term and the bulk law a linear one. Resolve the change in each law into latent heat associated with evaporation or condensation and sensible heat associated with the air and water temperature difference. Average those terms with the original equal weights. Verify their sum against two evaluations of the original full flux function. Radiation cancels in that comparison. The independent water calculation still requires a complete heat budget.

The actual water replay transports heat in all solver cells. Its feedback includes changed water temperature and advected heat from other reaches. The endpoint temperature difference can oppose the local fixed-state sensitivity. Do not multiply a local heat flux by the channel area and interpret the result as downstream water temperature. The model energy accounts, measured wind errors and water scores are separate tests.

## Private reproduction

Use revision `ec3a0436d` with these files added. Set up the earlier [water weather and transport](../delta_temp_transfer_20261230/README.md), [historical spatial air](../delta_spatial_air_20261230/README.md) and [marine weather](../delta_marine_air_20261230/README.md) cases. W is the earlier seven-day warmup archive, X the prepared study root and REF the read-only verification database. X contains the previously checked private runs in `temptransfer/aligned` and `temptransfer/join`, the central forecasts in `sky` and `sky_extra`, the original later September cache in `season`, the new single-cycle extracts in `marineair` and the state map at `spatialair/dwr.zip`. Use trusted caches only, an empty private output directory M, Python with assertions enabled, the project solver, NumPy, SciPy, pyshp and pyproj. Keep raw data and solver files private.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_regions_20261230"
export PYTHONPATH="$V/delta_marine_air_20261230:$V/delta_temp_cycles_20261230:$V/delta_light_20261230:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:$V/delta_spatial_air_20261230:$V/delta_west_air_20261230:$PWD/python:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$M"
python "$H/checks.py" -v
for day in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
    python "$H/replay_wind.py" "$day" "$W" "$X" "$M"
done
python "$H/score_wind.py" "$M" "$REF"
cmp "$M/results.json" "$H/results.json"
```

The reproduction checks the L channel digest, the original water scores, the earlier atmosphere and water source clocks, wind data hashes, archive identity, earlier temperature timing comparisons and atmospheric heat closure. The public summary does not provide the original observation archives.

## Diagnosing the direction of the error

After scoring the registered comparisons, we checked the signed residuals by lead in `summary.regions`. These are forecasts minus measurements, averaged over matched observations within a station, stations within a start and starts within a region. Report the contributing station and date counts because observations vary by lead. They do not affect any decision criterion. Inspect the first hour to see which differences are already present before a weather change has much time to act. The warmup and river boundary temperatures can influence early readings, as can differences between a point instrument and a channel mean.

For a fixed set of sites and starts, use `summary.paired_bias_L`. The early and late means refer to the first hour and days 8–14 of the regional control. The counts of negative early and positive late biases refer to station and start pairs, not individual quarter hours. A pair contributes only if it has both intervals. This checks whether different observation coverage can account for the pattern. Weather supports 332 to 334 hours depending on issue, so the final day is partial.
