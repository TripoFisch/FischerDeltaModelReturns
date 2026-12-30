# Channel weather and Delta water temperature

The [protocol](plan.md) was registered before the spatial runs. This study tests whether real station locations explain why a western pattern helped some water gauges while an inland pattern helped others. All dates had been seen in earlier research. The estimates describe retrospective development tests.

## Recheck station errors

From the project root, use Python with assertions enabled. The public check recomputes every site, lead, start, common-support mean and decision test. It verifies the stage before the forecast, station errors of both controls and the grid archive identity against the published earlier studies. It cannot reconstruct raw sensor reports.

```sh
O=tools/validation/delta_spatial_air_20261230
python -I "$O/review_map.py"
```

| Code | Surface weather | Initial water |
| --- | --- | --- |
| base | Original fallback | Original |
| TL | Earlier regional forecast | All eligible thermometers |
| I | Inverse squared distance | All eligible thermometers |
| D | Inverse distance | All eligible thermometers |
| N | Nearest reporting station, sharing ties | All eligible thermometers |
| without | Earlier regional forecast | Two excluded thermometers per run |
| P | Same weather as I | Two excluded thermometers per run |
| hold | No forecast weather | Last eligible observation at target |

The [travel and weather control](../delta_travel_sky_20261230/README.md) supplies exact intervals and the three pairs. Each paired score uses the calculation that withheld the target station and its partner. The weather is independent of thermometer location, measurement and exclusion. Only TL and without are the primary controls for the two restart cases. The comparison with base at Rio Vista is an additional safeguard. Keeping the last reading always uses the target's own observations. It is useful for judging instrumented sites and has more information than the withheld case.

Water temperature errors are differences from real station observations, in °C. Positive mean bias means a warm calculation. Each site has equal weight within a start. Each start has equal weight in the group. All comparisons with holding have the same measured times and sites in all methods and require a valid reading within 25 hours up to issue. The seven-start line is descriptive. The four lead rows give the full available period, first 24 hours, hours 24 through 168, then the rest through 334 hours or the earlier hydraulic end of 332 hours on November 19. The first measurement comes after issue.

## Georeferencing

The solver channel keys identify all 551 DWR historical grid centerlines. The two Cosumnes river extensions do not have matching DWR lines and retain TL weather. Follow the [DWR archive receipt](../bay_montezuma_20261229/axis-dwr.json), using the published archive SHA-256. Channel weather is at half the length of the polyline, invariant under reversal. Project station coordinates to the archive's NAD83 UTM Zone 10N before computing distance. All cells of a channel share weather, with separate local temperature and exchange area.

| Weather observation | Longitude | Latitude | Location source |
| --- | ---: | ---: | --- |
| KSAC | −121.49597 | 38.50674 | [NWS Sacramento Executive](https://forecast.weather.gov/MapClick.php?CityName=Sacramento&lat=38.5137&lon=-121.498&site=STO&state=CA) |
| KSCK | −121.22361 | 37.88972 | [NWS Stockton Metropolitan](https://forecast.weather.gov/MapClick.php?zoneid=CAZ158) |
| KSUU | −121.95000 | 38.26667 | [NWS Travis Air Force Base](https://forecast.weather.gov/MapClick.php?FcstType=text&lat=38.1069&lg=en&lon=-122.2623&unit=1) |
| SFXC1 | −122.026 | 38.200 | [Rush Ranch in the observation catalog](../../../regions/sf-bay-delta/overlays.toml) |

These are observation-station coordinates. Forecast pages can change which station they show. No observations from those pages enter the study.

## Meteorology and heat

Use [the earlier station filters](../delta_west_air_20261230/README.md) and verify the same observation receipts. At each UTC clock hour subtract the equal-station mean of the available cycles from the spatial estimate. Each variable has its own footprint. Rush Ranch has no cloud data and is absent from the earlier dates. An absent reading has no weight. Two reporting stations are needed for a contrast. Every run checks that support across all 24 hours.

Interpolate the hourly anomaly in UTC onto the five-minute solver clock. Apply it to TL at the water surface only. Ramp to full contrast over one hour and limit humidity to saturation. For cloud, divide TL sunlight by its original cloud factor and multiply by the local factor using the same shortwave formula. Both original exchange laws see the same local conditions. Wind, pressure, solar geometry, incoming water, drainage and transport are unchanged. This sparse field cannot resolve local fronts or estimate a changing marine intrusion from observations after issue.

Check the warm calculation and all four restart adjustments against original receipts. Require equal initial heat, then close each new budget independently, including the temperature analysis offset. Exchange is in joules. Water weighted by temperature is in m³ °C. Surface heat exchange is allowed to vary spatially. No conservation constraint forces the atmospheric exchange to equal TL.

## Repeating the private study

Use revision `db6f361c5` with this folder added. Follow [the prior weather replay guide](../delta_west_air_20261230/README.md) for prerequisites and input paths W, X, PKG and REF. Keep the matching project solver, NumPy, SciPy, pyproj and pyshp available. Use trusted water caches only. Put the DWR ZIP in a new private output directory M as `dwr.zip`. The original study used a saved copy of the earlier DWR archive. The code checks its digest before opening it. Do not publish the private inputs.

```sh
set -eu
V="$PWD/tools/validation"
A="$V/delta_west_air_20261230"
O="$V/delta_spatial_air_20261230"
export PYTHONPATH="$A:$PWD/python:$V/delta_thermal_memory_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$O/checks.py" -v
for d in 09-18 11-19 10-18 11-02 08-19 09-03 10-03
do
    python "$O/gridair.py" "$d" "$W" "$X" "$PKG/gauges.sqlite" "$M"
done
python "$O/assess_map.py" "$M" "$REF"
```

Compare the generated results in M with the saved results. Missing originals, unsupported station counts, unequal clocks and failed budgets stop the replay. The observation archive is read for scoring only after the new water calculations finish.

## Independent location checks

[Footprint examples](footprint.json) show the weather weights at each measured channel's center. These weights were calculated after registering the study, using the state map and station catalog alone. They do not weight or select any water temperature observations. Three-airport weights apply when Rush Ranch is absent, including all cloud contrasts. Four-station examples apply only when all four support that variable and clock hour. The estimates do not account for the thermal history of water arriving from a different channel.

With airport coverage alone, the inverse-square treatment gives Travis about 60% of the weight at the Rio Vista channel. Stockton receives 66% at Old River near Highway 4. No location-dependent weights were fitted to those temperatures.

Recreate the location examples with the same private grid archive and Python environment.

```sh
python "$O/footprint.py" "$M/dwr.zip" > "$M/rebuilt-weights.json"
cmp "$M/rebuilt-weights.json" "$O/footprint.json"
```


## Inspecting variability after scoring

The [sensitivity table](sensitivity.json) was added after looking at the registered outcomes. It describes how much individual starts and stations influenced the aggregate. It uses all available comparisons against the matching control, without requiring a recent observation for holding. It also counts each station and start separately. The leave-one-start-out numbers omit only one period from the summary calculation. None of the records were removed from the original comparison and the heat runs were unchanged. These are descriptive checks on seven periods, with no claim of independent verification.

```sh
python -I "$O/sensitivity.py"
```
