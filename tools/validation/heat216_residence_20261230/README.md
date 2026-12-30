# Heat storage, additional Delta thermometers and point forecasts

All nineteen questions here have dated experiment records. The [design](design.md) fixes the clocks and decision criteria. No result in this bundle changes the published model. The observations and weather are available from historical archives under the conditions of the original research. An observation timestamp tells us when a sensor sampled the water. The archive cannot show that the forecast system had that sample by launch.

## Main finding

Ten additional thermometers provide 18,031 measurements on seven historical launches. Five of the ten report only for one qualifying launch each. Each row below uses the same time and station pairs within its own group. The entries are water temperature root mean square errors in °C. Average the station errors within each launch, then give each launch equal weight. The forecast ends after 334 hours on six starts and 332 hours on the other.

| Estimate | Ten added stations | Five added stations present every launch | Six original stations |
| --- | ---:| ---:| ---:|
| Hold the latest reading | 0.98318 | 0.99779 | 0.84688 |
| Calculated channel water | 0.97931 | 0.98961 | 0.81555 |
| Transfer the slow change in other point forecasts | 0.80720 | 0.81384 | 0.58528 |
| Let the atmosphere damp the point adjustment | 0.78876 | 0.79471 | 0.58219 |

The former six-site method scores 0.54180°C there. The transfer estimates exclude the target's channel from the other forecasts. Estimates for new locations retain local fast changes and start from the most recent accepted reading. A finite difference of the atmospheric heat law gives its sensitivity to a temperature change. Dividing that by the heat capacity of the water at the modeled depth estimates how fast the initial discrepancy decays.

At the ten additional sites the damped point forecast beat calculated water on six dates, holding on four and both together on three. After seven days, its average error was 0.93581°C, versus 1.01275°C in the channels and 1.12972°C holding. These averages do not meet the repeated-start and change criteria. The [whole-launch comparison](thermblocks.md) separates the strength of the evidence against raw water from the uncertainty against holding. The [timing check](thermreceipt.md) found no receipt by issue in the retrospective temperature archive. This is not evidence of a late report by an agency. A live forecast claim requires a prospective record of what was available at that time. No matched competitor forecast was present.

## Research trail

- [Storage geometry](ponds.md) recovers the water surface from hydraulic curves. [Direct exchange](pondflux.md), [thermal history](pondmemory.md) with its [safety limit](pondmemory-guard.md), and [layering](pondlayers.md) address three independent mechanisms. Applying the full flux to mixed pools improved the day-to-day signal but worsened mean temperature at all six earlier channels.
- The [station inventory](pondsites.md) exposed a distant false polygon assignment. The [closure study](pondoutline.md) and [viewer geometry test](pondpaint.md) preserve the original input and consumers in the corresponding dated notebook snapshots. They check geometry submitted to the browser. They do not measure rendered pixels or hydraulic circulation.
- [Additional temperature channels](pondchannels.md) and [Liberty Island](liberty.md) test more sensor locations. The [RRI map check](rri.md) and [independent sensitivity](rritemp.md) keep Rough and Ready Island separate. The location is plausible but its accuracy and identity remain unresolved. It never becomes a donor.
- [Dense observations](donorheat.md) and [hourly observations](donorhour.md) test an initialization increment only in the donor's measured water. These are direct runs with an explicit joule ledger. The hourly intervention moved remote channel scores by about 0.0002°C, much too little to interpret as established skill.
- [Regional sharing](thermfront.md) and its [criteria](thermfront-gates.md), [routine-site guidance](harbortrend.md), [surface relaxation](thermdecay.md) and [later thermal arrivals](thermpulse.md) are point predictions. Their scores do not change simulated channel water. [Target timing and accuracy](thermreceipt.md) and [whole-launch uncertainty](thermblocks.md) show why lower averages alone are inadequate.

## Public checks

Run from the root of this repository in standard Python 3.11 or newer, with assertions. No archive or third-party dependencies are needed for the aggregate audits. They check links among the measurements, launch receipts, energy accounts, geographic references, scores, support and resampled results. They cannot recreate private time series.

```sh
set -eu
Z="$PWD/tools/validation/heat216_residence_20261230"
for script in "$Z"/audit*.py
do
    python -IB "$script"
done
```

## Rebuilding with the research archives

Use an isolated process with the same solver, NumPy, SciPy, pyproj and Shapely 2.1 or newer. Preserve the read-only W, X, REF and OPTICS_MAP archives in the [prior heat and wind study](../heat216_optics_20261230/README.md), including the Turner Cut site catalog at X/turner/web/sites.json. PKG contains the November 19 as-of case in the directory named 20261119T1200Z-asof. Only its hydraulic geometry tables supply the fixed curves. U must be a new writable scratch directory outside the repository. The pinned source configuration, checksums and control arrays are required. The geometry audit loads its earlier pool source from the frozen notebook snapshots.

```sh
set -eu
export U W X REF PKG OPTICS_MAP
V="$PWD/tools/validation"
O="$V/heat216_optics_20261230"
Z="$V/heat216_residence_20261230"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/python:$PYTHONPATH"
for name in heat216_margin delta_heat_mud delta_quality_paths delta_thermal_memory delta_sky_heat delta_travel_heat delta_water_tags delta_light delta_temp_cycles delta_heat_sources delta_heat_flux delta_heat_influence delta_heat_renewal delta_heat_change delta_heat_events delta_heat_pulses delta_heat_upstream delta_heat_origins delta_heat_branches heat216_optics heat216_residence
do
    export PYTHONPATH="$V/$(printf '%s' "$name")_20261230:$PYTHONPATH"
done
python "$Z/checks.py"
for study in ponds pondsites pondoutline pondpaint
do
    python "$Z/$study.py"
    cmp "$U/$study.json" "$Z/$study.json"
done
python "$O/batch.py" control
for study in pondflux pondmemory pondlayers donorheat donorhour
do
    python "$O/batch.py" "$study"
    python "$O/measure_optics.py" "$study"
    for suffix in levels changes
    do
        cmp "$U/$study-$suffix.json" "$Z/$study-$suffix.json"
    done
done
python "$Z/capture.py"
for study in pondchannels liberty rri thermfront harbortrend thermdecay thermpulse thermreceipt thermblocks rritemp
do
    python "$Z/$study.py"
    cmp "$U/$study.json" "$Z/$study.json"
done
```

The launchers run three isolated workers. The full experiment covers seven restored controls, 105 trial replays and fourteen extra-channel captures. A no-donor case must reproduce the unchanged thermal archive byte for byte. The independent check scripts recompute the derived check summaries from the submitted aggregates. Archived observation and solver files remain private.
