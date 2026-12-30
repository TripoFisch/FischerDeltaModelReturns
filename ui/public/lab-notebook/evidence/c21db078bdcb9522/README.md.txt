# Solar exposure, thermal storage and winds over Delta channels

Each [registered study](design.md) has a dated notebook entry. These are development experiments on seven previously opened starts in August–November 2026. No operating setting or station position changed.

## What the measurements establish

The main comparison has 50,345 CDEC water temperatures in 39 station and launch combinations. Compute root mean square error in °C per site first, then average sites within each launch and the seven launches equally. The reported horizon ends after 334 hours on six starts and 332 hours on November 19. The [earlier temperature study](../delta_heat_events_20261230/combined.md) supplies the control. Its channel forecast came from the C restart with archived single-cycle weather. The station estimate includes local information and a 25-hour handoff. The two estimates answer different questions.

| Primary calculation | Channel RMSE (°C) | Station RMSE (°C) |
|---|---:|---:|
| Hold the last accepted reading | 0.84688 | 0.84688 |
| Earlier controls | 0.81555 | 0.54180 |
| [Incidence-dependent reflection](reflection.md) | 0.82416 | 0.52930 |
| [Projected bank shade](shadow.md) | 0.82001 | 0.53467 |
| [Optical energy returned from a bed store](sedlight.md) | 0.81603 | 0.54169 |
| [Daily solar energy redistributed across reaches](redistribution.md) | 0.81899 | 0.54118 |
| [Alternate thermometer sampling](instrument.md) | 0.81627 | 0.54342 |
| [Wind relative to the current](slip.md) | 0.81396 | 0.53922 |
| [Shelter within the water strip](fetch.md) | 0.80864 | 0.55171 |
| [Transport-cell current and direction](windcells.md) | 0.81397 | 0.53928 |
| [Spatial interpolation of wind direction](localwind.md) | 0.81399 | 0.53917 |

The first three solar and storage scenarios gave small or uneven changes. Changing the received daily amount mattered more for station error than shifting absorption through the day. A [map and registry check](chainage.md) found a 1,256 m separation in hydraulic units between the temperature and conductivity locations at Rio Vista. The projected point was also far from the model centerline. Rerunning the comparison at several locations left the existing controls ahead overall. Verify the actual installation and depth before relocating the point.

The [relative-wind correction](slip.md) helped at Mallard Island, Rio Vista and Beldon Landing but raised channel errors inland. It beat the reversed and perpendicular controls. A [shared thermometer error calculation](windbias.md) found that the station advantage survived modest assumed calibration offsets. The underlying solver improvement was sensitive to losing one launch. The sensitivity uses mean squared errors to isolate the effect of a bounded offset analytically, without replacing the registered RMSE measure.

The [wind direction comparison](windfield.md) scored local, central and midpoint directions. It used four stations, but most qualifying observations came from Rush Ranch and only four starts contributed to the primary result. Directional disagreement grew into the second week. The [cell-scale current](windcells.md) and [spatial direction](localwind.md) checks retain the same air and water sources. Their individual ledgers and notebook decisions are separate from the air comparison.

## Where heat could affect salt

The [quarter-hour pairs](density.md) and [exact-hour pairs](hourly.md) use specific conductance at 25°C. The upper and lower salinity groups are separated in time, so neither measures a vertical profile. Hourly matching recovered 80 qualifying 25-hour intervals with appreciable salinity contrast, 78 at Mallard Island. The [thermal-only comparison](buoyancy.md) found only a few density changes from heat as large as the comparison salinity signal. The simulated changes missed those cases. Keep the salinity evidence separate from forecast scores. No observed temperature or conductivity after issue entered a forecast.

## Checks with the repository alone

Use Python 3.11 or later with assertions enabled. From the repository root run the standard-library checks.

```sh
V="$PWD/tools/validation"
Z="$V/heat216_optics_20261230"
for p in "$Z"/audit_*.py; do python -IB "$p" || exit 1; done
```

[The overview](audit_summary.py) verifies all 189 direct replays from the receipts, including seven controls, seven instrument runs with four sampling choices each and 175 changes to the surface calculation. The other scripts check the public aggregates, supports, digests, common controls, heat accounting and decision rules. Each direct study has a levels file, a daily changes file and a checks file. The levels file contains station errors and paired counts, input receipts, transport heat residuals and the supplementary forcing calculation. The changes file contains the event comparison, including adverse changes. The summary checks do not reconstruct private measurements or validate the physical parameters.

## Reconstruction with the private archives

Use a clean isolated process with the matching Sturgeon 2.1.5 physics, compatible native solver, NumPy, SciPy, pyproj, Shapely 2.1 or newer and the earlier thermal research dependencies. Use the repository root as the working directory. Set W and X to the read-only [archived thermal inputs](../heat216_margin_20261230/README.md) for the six historical runs and the September extension plus prior controls. REF is the frozen gauge database. OPTICS_MAP names the archived geometry extract verified by the [Turner Cut study](../delta_turner_maps_20261230/map.json). The seven named GFS extracts must already exist under the marineair directory of X. U must be a fresh, writable scratch directory outside the repository. Preserve the earlier read-only source files.

```sh
set -eu
export U W X REF OPTICS_MAP
V="$PWD/tools/validation"
Z="$V/heat216_optics_20261230"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/python:$PYTHONPATH"
for name in heat216_margin delta_heat_mud delta_quality_paths delta_thermal_memory delta_sky_heat delta_travel_heat delta_water_tags delta_light delta_temp_cycles delta_heat_sources delta_heat_flux delta_heat_influence delta_heat_renewal delta_heat_change delta_heat_events delta_heat_pulses delta_heat_upstream delta_heat_origins delta_heat_branches heat216_optics
do
    export PYTHONPATH="$V/$(printf '%s' "$name")_20261230:$PYTHONPATH"
done
python "$Z/checks.py"
for s in chainage density hourly buoyancy windfield
do
    python "$Z/$s.py"
    cmp "$U/$s.json" "$Z/$s.json"
done
python "$Z/batch.py" control
for s in reflection shadow sedlight redistribution slip fetch windcells localwind
do
    python "$Z/batch.py" "$s"
    python "$Z/measure_optics.py" "$s"
done
python "$Z/instrument.py"
python "$Z/measure_optics.py" instrument
python "$Z/windbias.py"
cmp "$U/windbias.json" "$Z/windbias.json"
for s in reflection shadow sedlight redistribution slip fetch windcells localwind instrument
do
    for p in levels changes
    do
        cmp "$U/$s-$p.json" "$Z/$s-$p.json"
    done
done
```

Exact byte comparisons require the same underlying numerical libraries, order, original data receipts and native solver. Different builds can change floating-point output or array digests. Do not silently replace recorded evidence. The 21 synthetic checks cover physical limits, clocks, orientation, heat storage, signs, sensor registers and the offset formula. The transport launcher uses three worker processes and requires the restored control to agree exactly.

The [archived weather source](../delta_marine_air_20261230/README.md) credits [Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for extracts of [NOAA GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/). The transformations here derive wind components, directional errors and relative speeds. The cycle and native publication precede forecast issue. Later archive retrieval does not demonstrate that each extraction or thermometer report arrived in production on time. Station calibration, local wind height, canopy, vertical mixing and bed transmission remain uncertain. No independent season or simultaneous competitor forecast was available.
