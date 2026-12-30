# Temperature at a gauge, at an inflow and after transport

Three tests answer different questions. The six interior thermometers are separate from the six upstream and coastal inputs. The archive is a later retrieval. Neither measurements with early timestamps nor reconstructed water establish what was actually available to a forecaster. These seven starts have already informed development. No protected starts or operational forecasts are scored here.

| Question | Registered method | Evidence |
| --- | --- | --- |
| Can the latest reading bridge the first tide? | [Transition](delta-temperature-handoff.md) | [Quarter hours and days](handoff.json) |
| Can a gauge provide its own rapid cycles? | [Wave separation](delta-temperature-waves.md) | [Amplitudes and errors](waves.json) |
| What happens as different water arrives? | [Water labels](delta-temperature-parcels.md) | [Replacement estimates](parcels.json) |
| Should a disputed temperature change be discounted? | [Model spread](delta-temperature-agreement.md) | [Comparisons](agreement.json) |
| Is there an error at the inflows themselves? | [Source check](delta-temperature-source.md) | [Daily errors and coverage](source.json) |
| Can local weather estimate that change? | [Thermal response](delta-temperature-inflow.md) | [Errors by source](inflow.json) |
| Can the measured daily cycle be carried forward? | [Water cycles](delta-temperature-rhythm.md) | [Boundary results](rhythm.json) |
| Does it help downstream? | [Full heat replay](delta-temperature-routed.md) | [Interior temperatures](routed.json) |

The first four experiments adjust estimates at thermometers only. Base is the reconstructed fallback heat calculation. Eligible uses archived forecast air and wind with prior weekly humidity and cloud profiles and a travel-limited temperature restart. Holding keeps the latest prior thermometer reading. Change adds forecast departures from the first predicted cycle to the preceding measured cycle mean. Each prediction uses observations timestamped no later than issue. The earlier [control study](../delta_light_20261230/README.md) defines support and both daily range checks. The equal error is the mean of station root mean square errors within each start, averaged across starts. Pooled values give each reading equal weight. Signed errors are predicted minus measured in °C. Daily temperatures are means of supported hours. These numbers cannot determine fish behavior or presence.

Only the last experiment changes water temperatures in the channel calculation. It reuses the hydrodynamics. The inflow experiments separately measure departures at the sources on their own clocks. Sparse sensitivity columns count readings against 75 percent of the elapsed hours. Several sites report four times an hour, so this column alone cannot establish time coverage. The last days of replays finish at hour 334 or 332. Any unscored input tail after the supported lead remains on the previous constant. Heat and sensitivity bounds refer to numerical checks rather than measurement uncertainty.

## Replay

Run from the repository root using the project runtime and compiled transport helpers. As in the [preceding archive guide](../delta_light_20261230/README.md), W contains six trusted local water reconstructions. X contains the September 18 case, single-cycle weather files, switch, travel and water label arrays. REF is the pinned gauge archive. OUT is a new private scratch folder. Never load untrusted water caches. The short checks require the project environment and public reports only.

```sh
V=$PWD/tools/validation
Q=$V/delta_temp_cycles_20261230
export PYTHONPATH="$PWD/python:$V/delta_light_20261230:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$Q/checks.py"
mkdir -p "$OUT/routes"
for k in handoff waves parcels agreement
do
  python "$Q/$k.py" "$X" "$REF" > "$OUT/$k.json"
  cmp "$OUT/$k.json" "$Q/$k.json"
done
for k in source inflow rhythm
do
  python "$Q/$k.py" "$W" "$X" "$REF" > "$OUT/$k.json"
  cmp "$OUT/$k.json" "$Q/$k.json"
done
for k in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
  python "$Q/routed.py" "$k" "$W" "$X" "$REF" "$OUT/routes"
done
python "$Q/routed.py" verify "$OUT/routes" "$REF" > "$OUT/routed.json"
cmp "$OUT/routed.json" "$Q/routed.json"
```

The independent native comparison initially detected a rounding difference between averaging functions. The scorer reproduces the earlier operation order and separately checks both estimates within one ten-billionth of a degree. Both the change and forecast controls must match their recorded metrics exactly. Preserve the environment when comparing numerical digests.
