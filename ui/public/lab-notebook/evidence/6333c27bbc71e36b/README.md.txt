# Delta thermometer guidance and weather support

These 17 registered questions continue the [point and storage work](../heat216_residence_20261230/README.md). The [shared study design](design.md) fixes the seven historical launches, measurement rules, station groups and decision criteria. All cases are research replays on the same development dates. None is an issued forecast or a replacement for a channel temperature. The suggested next test is an independent season with time-stamped forecast and thermometer receipts.

## What changed in the comparisons?

Each number below is a root mean square error in °C at the gauge, averaged first across eligible gauges on each date, then across seven launch dates. Smaller errors mean closer agreement. The earlier six gauges have 50,345 simultaneous readings on 39 station and launch pairs. The ten additional gauges have 18,031 readings on 40 pairs. Five of those ten have measurements on every date. These are different groups with different coverage.

| Method | Earlier six | Additional ten |
|---|---:|---:|
| Hold the most recent reading | 0.847 | 0.983 |
| Modeled channel water | 0.816 | 0.979 |
| Previous point estimate for each group | 0.542 | 0.789 |
| Shared increments and measured cycles | 0.576 | 0.769 |
| Attenuate the point adjustment on net cooling days | 0.537 | 0.729 |
| Use a rolling 24-hour heat window | 0.531 | 0.723 |
| Same rolling window, four-hour sensor delay | 0.539 | 0.742 |

The rolling result is a selected sensitivity test. It won against both holding and the channel at six of seven earlier-site launches and four of seven additional-site launches. Its gain against the previous point estimate could change sign when whole dates are resampled. A permanently shifted thermometer and an outage are different tests. Neither establishes that any instrument malfunctioned. There is no timing-matched external competitor forecast in this set.

## Study sequence

- [Weather clocks](skyspan.md) and [forecast sampling](bundletail.md) found no launch with a complete 336-hour intersection of water and forecast meteorology. Six reach hour 334 and one reaches hour 332. See the [source timing and next extraction procedure](weather-tail.md). No live feeds were queried.
- [Direct weather cutoffs](shortweather.md) and [daily means versus hourly fluctuations](synoptic.md) use 35 and 21 full solver replays respectively. Three, seven or ten days mean the last available three-hour sample no later than that limit. At the cutoff the previous complete forecast day is repeated. The name observed means repeating the weekly cycle of weather observed before launch. It never means subsequent observations.
- [Network delays](networklag.md), [heat impulse transfer](heatimpulse.md) and [gap estimates](gapbridge.md) isolate a one-hour donor screen, then test retaining the earlier thermal history, modeled warm-up increments and previous-day changes. Only genuine data count toward the donor threshold.
- [Daily and lunar cycles](dailyrange.md) and [independent clocks](clockgrid.md) separate target and donor delays. A win against stale holding can disappear when measured against fresh holding.
- [Paired heat pulses](advective.md) add 14 full temperature simulations to measure the response to a reversible intervention throughout moving water. [Point offsets](pointbias.md) ask whether a fixed sensor effect behaves differently from a departing water parcel. In the pulse receipts the imposed energy is reported separately. No physical input was changed outside the trial.
- [Heating versus cooling](convective.md) and [timing controls](coolorder.md) test two possible explanations, reduced influence throughout the period and the order of cooling events. The timing effect alone remains uncertain.
- [Daily donor omissions](cooldonors.md) and [moving 24-hour window](coolwindow.md) replay earlier point control trajectories at identical time, channel and station. In those receipts previous means the earlier six-site point estimate at the original gauges and the damped shared forecast at the ten others. The daily0 and daily4 fields in coolwindow refer to the rolling calculation. Numeric suffixes 0 and 4 indicate hours withheld across the network.
- [Weather dependence of point predictions](coolcut.md) reconstructs each input forecast, including donor weather, under each previously simulated cutoff. In that receipt all is the full weather point estimate and channel is unadjusted water. The five weather scenarios use identical observed history. [Sensor offsets](cooloffset.md) enumerate all sign assignments for the six routine donors and independent persistent offsets at the additional targets. This conditional sensitivity keeps the underlying thermal simulation fixed.

## Reading the evidence

Every study has a dated plan, calculation, public JSON evidence, aggregate checks and standard-library audit. For temperature cases, each score array begins with the paired observation count followed by RMSE in the order given by methods. Missing bands have no score. The public audits verify identical support, historical controls and regenerated aggregates. They cannot reproduce the private time series. Launch-block resampling keeps each entire observation window together. The resulting intervals describe this small set of launches. They do not account for seasonal coverage, gauge calibration or selection of variants after earlier comparisons.

The [offline point calculation](point_shadow.py) needs NumPy only. It receives a measured temperature anchor, the estimated local daily and tidal changes from pre-cutoff data, other channels' slow forecast increments, and channel thermal arrays. It checks observation cutoff, available forecast duration, weather release and donor exclusions. Candidate rows with insufficient donor coverage use the local channel change. All results are marked unissued. This module does not build a solver, load a live source, reconstruct missing receipts or publish a forecast.

Run the public evidence checks from the repository root with Python 3.11 or newer and assertions enabled.

```sh
set -eu
Z="$PWD/tools/validation/heat216_weather_20261230"
for script in "$Z"/audit_*.py
do
    python -IB "$script"
done
```

## Rebuild using authorized historical archives

Use an isolated research environment with the same numerical dependencies and verified native module as the [preceding calculation](../heat216_residence_20261230/README.md). W and X are its prior read-only experiment stores. REF is the pinned read-only gauge database. The X archive must retain the two original weather bundles, including the object inventories and final surface index files. T is the output of the [earlier point study](../heat216_margin_20261230/README.md), containing matched/. BASETHERM is the previous storage study output, containing expanded/control/. Both must be mounted read-only. Choose an empty U outside the repository. No archive may be refreshed during this calculation.

```sh
set -eu
export W X REF T BASETHERM U
mkdir -p "$U"
V="$PWD/tools/validation"
Z="$V/heat216_weather_20261230"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/python:$PYTHONPATH"
for name in heat216_margin delta_heat_mud delta_quality_paths delta_thermal_memory delta_sky_heat delta_travel_heat delta_water_tags delta_light delta_temp_cycles delta_heat_sources delta_heat_flux delta_heat_influence delta_heat_renewal delta_heat_change delta_heat_events delta_heat_pulses delta_heat_upstream delta_heat_origins delta_heat_branches heat216_optics heat216_residence heat216_weather
do
    export PYTHONPATH="$V/$(printf '%s' "$name")_20261230:$PYTHONPATH"
done
python "$Z/checks.py"
python "$Z/campaign.py"
python "$Z/run_weather.py"
python "$Z/run_patterns.py"
python "$Z/run_advective.py"
for study in skyspan bundletail shortweather synoptic networklag heatimpulse gapbridge dailyrange clockgrid advective pointbias convective coolorder cooldonors coolwindow coolcut cooloffset
do
    python "$Z/$study.py"
    cmp "$U/$study.json" "$Z/$study.json"
    python -IB "$Z/audit_$study.py"
done
```

The direct solvers use three processes sequentially by study. Run the entire private sequence only within a dedicated bounded compute allocation. Controls, point and weather archive digests, and source geometry checks stop the replay on disagreement. All changed forcing arrays and detailed thermometer data stay in the private scratch directory. Only comparative evidence and executable checks belong in the repository.
