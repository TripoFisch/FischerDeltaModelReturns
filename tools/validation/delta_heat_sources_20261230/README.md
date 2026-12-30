# What controls water temperature before a forecast?

Two historical experiments use the same seven Delta warmups. Neither experimental control changes the operating forecast. The [source plan](plan.md) describes the original comparison and the added air exchange test. The [early restart](restart.md) follows a different question, whether an initial measured gradient can survive transport. These are development periods. The thermometer archive was retrieved later.

## Review without private inputs

Run these commands from the project root with standard Python and assertions enabled.

```sh
H=tools/validation/delta_heat_sources_20261230
python -I "$H/review.py"
python -B "$H/compare.py"
```

The first command checks [warmup scores](results.json). The second checks the [restart scores](initialization.json) and reproduces the acceptance tests for the two donor configurations. Results contain diagnostic aggregates and model checks, with no raw thermometer or hydraulic time series.

## How to read the source experiment

Compare the original warmup with an artificial water mass held at its starting temperature at every inflow, with no atmospheric heat exchange. Keep every hydraulic interval identical. In the forward order restore the nonmarine freshwater ports, sea boundary, drainage, then surface heat. Reverse this sequence for the second order. A source effect is the signed change when that source is restored. Average the two changes and retain their absolute gap. An inflow temperature only acts when water enters. The freshwater port group includes the configured default for otherwise unassigned external ports, including withdrawals if they reverse.

In the result, `R` means freshwater, `S` sea, `D` drainage and `A` atmosphere. Each change is in °C at a thermometer channel after transport, including heat imported from other channels. They describe the simulated temperature, rather than an estimate of which source was measured incorrectly. The two switch orders distribute interactions differently. Their spread is a diagnostic, not a confidence interval.

For each site and start, the final mean error equals the initial uniform model temperature minus the first observed mean, minus the observed change between windows, plus neutral drift and the four modeled contributions. The early error instead uses the average *evolving* modeled temperature on the first matched readings. Growth in a source effect is its change between those windows.

The influence tests add 1°C to the initial state or to all freshwater ports in turn, then 10 W/m² to atmospheric heat instead. Each keeps all ordinary sources active. Compare the perturbation with the control after thermal transport. An influence of 0.5°C per degree added does not prove that half of an observed error is due to that particular source.

The [existing heat solver](../../../python/fdmr_plugins/transport/surface_exchange.py) supplies the neutral bulk coefficients and radiation. The blend applies equal weights to the empirical and bulk fluxes. The bulk case recovers the separate term by subtracting the original from twice the blend. Both see exactly the same pre-issue weather. No change enters the hydraulic solution.

## How to read the restart experiment

The first 25 hours provide donor residuals and prior exchange flows. Start at the same water volumes at hour 25. The available run uses every supported donor. In the withheld run each western and inland pair is omitted from its own update. Solve the earlier [exchange graph](../delta_thermal_memory_20261230/network.py) twice. Method D extends the measured temperature residual along the hydraulic connections. Method E also limits changes according to the volume held compared with 25 hours of exchange. Apply only to wet channels and pools and record the energy increment. Count skipped updates as unchanged, keeping the same scored pairs.

After the restart use the original water flow, surface laws and boundaries until forecast issue, with no more thermometer updates. Final verification is disjoint from the first 25 hours. Each split control must exactly reproduce its uninterrupted counterpart at the six channels.

## Measurement and support

Use unflagged CDEC water temperature in °C with exact quarter-hour timestamps and the same range and archive checks as [the prior measurement study](../delta_thermal_memory_20261230/README.md). For comparison of initial and final states use the first and last 100 clock marks, requiring 75 or more measured values in each. A temperature error is forecast minus observation. The score is root mean square error from matched readings at each station, averaged over available stations within a date, then equally over dates. Only the two station groups from the [previous wind test](../delta_heat_regions_20261230/plan.md) enter the regional summaries. The first post-issue hour retained in the source record is historical context from that study.

## Private reproduction

Use revision `d3f7f944a` plus these files. Follow the archived [water provenance](../delta_water_tags_20261230/README.md) and [temperature transfer](../delta_temp_transfer_20261230/README.md) guides. W contains the historical water and quality inputs. X is the private study root, including the September 18 case under `season/09-18` and verified earlier warmups under `temptransfer/warm`. REF is the frozen read-only gauge database. OUT must be a new private output directory. Use the project Python environment with NumPy, SciPy and the trusted native solver. Only load trusted original caches.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_sources_20261230"
export PYTHONPATH="$PWD/python:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir -p "$OUT"
python "$H/checks.py" -v
for d in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
  python "$H/warmup.py" "$d" "$W" "$X" "$OUT"
  python "$H/exposure.py" "$d" "$W" "$X" "$OUT"
  python "$H/early.py" "$d" "$W" "$X" "$OUT" "$REF"
done
python "$H/measure.py" "$OUT" "$REF"
cmp "$OUT/results.json" "$H/results.json"
python "$H/compare.py" "$OUT" "$REF"
cmp "$OUT/initialization.json" "$H/initialization.json"
```
