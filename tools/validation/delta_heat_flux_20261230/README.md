# Incoming heat and the direction of a temperature update

Four linked historical tests use the same seven development starts in August through November 2026. They keep the measurements, locations and controls of the earlier studies. Nothing in these scripts modifies operational defaults or the earlier evidence.

## Public checks

Use Python with assertions enabled and the standard library. Set the import path for the [earlier paired comparison](../delta_heat_sources_20261230/README.md).

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_flux_20261230"
export PYTHONPATH="$V/delta_heat_sources_20261230"
python -B "$H/verify_flux.py"
python -I "$H/check_imports.py"
python -B "$H/check_anchor.py"
python -I "$H/check_river.py"
```

The following records contain aggregate scores and control checks. Temperature and temperature errors are in °C. A positive bias means the calculation was warmer than the measurements. The score is the root mean square error for each station and start, averaged equally over supported sites within a start and then over starts. Keep late archive retrieval distinct from measurement time.

## Which way should temperature information travel?

The [directional protocol](plan.md) and [restart results](initialization.json) cover the warmup before forecast issue. Three candidate fields use the same early measurements and earlier hydraulic graph. Every water segment, pool and junction has a place in the graph. Each channel is represented by its mean when estimating the update. The complete solver carries that update after the restart.

Measure the positive and negative discharges at each opening separately over the first 25 hours. The graph records their time averages in m³/s. The matrix entry at row *i* and column *j* is the fraction of the anomaly at *j* assigned to *i*. For F, divide flow from *j* to *i* by total inflow at *i*, including positive external flows. For M, reduce the numerator to the smaller of the two directional flows. For U, change the direction of inference, dividing flow from *i* to *j* by the total leaving *i*, including withdrawals. A tide boundary has no inferred anomaly. The U assumption is a test of source inference from downstream observations. It never runs physical transport backward.

Clamp the measured donors at their early differences. Solve the linear mixing equations only for water reachable from an anchor. Other locations stay at zero adjustment. The report checks the linear residual, the maximum donor range, energy added, preservation of water volumes by the original update routine, held-out stations and physical heat budgets. The fraction in the flow report is the sum of paired rates across a channel's ends divided by gross incoming flow. It measures the reversible share of average discharge over this window. It does not establish how far any parcel traveled.

The available runs use all supported donors. Each withheld run omits one western and one inland station together. The previous D and E scores are in the [original record](../delta_heat_sources_20261230/initialization.json). The water is scored over the last 25 hours of warmup, using exactly the same matched support as the original. These are initialization diagnostics, not post-issue scores.

## How accurate is the assumed incoming heat?

The [input protocol](imports.md) and [volume comparison](imports.json) examine the six configured CDEC boundary temperature sources. Apply their named assignments first and the configured fallback last. Several ports can share an assigned thermal series. Count positive external rates separately and retain withdrawals only for the hydraulic diagnosis. The single open sea boundary has one measured-direction channel connection, no attached external ports or pools. Use its positive volume into the modeled water. Agricultural drainage is modeled separately and is outside this six-source comparison.

For every valid thermometer timestamp, sum the positive rates in the three five-minute intervals ending at the observation, each multiplied by 300 seconds. A reading is a proxy for that quarter, not for unobserved hours between reports. Bias is the sum of volume times error divided by total matched volume. For RMS error use squared errors in the same weighted mean, then take its square root. A sensor with fewer than 48 positive-flow matches is left unscored. Compare the raw earlier unweighted errors before volume weighting, verify clocks and counts, and track the measured fraction of entering volume. Temperature at a configured source does not independently verify other inflows assigned the same temperature.

The [recent level protocol](anchor.md) and [source predictions](anchor.json) repeat the earlier [cycle estimator](../delta_temp_cycles_20261230/rhythm.py) with exactly the same supported measurement archive. The last measured value held unchanged is called `last`. The daily plus tidal cycle recentered on that reading is `latest`. The same two cycles with the median of recent residuals give `robust`. The solar cycle alone with that median gives `daily`. No future measurement enters a prediction. Where the week of history is insufficient keep the original uncorrected source temperature. The density check removes cases with fewer measured timestamps than 75% of the forecast hour count. It does not require every hourly slot to have a reading.

## Does the recent level help after transport?

The [transport plan](river.md) and [transport scores](river.json) compare the six-hour median and both cycles with the default temperature at all sources. Only the temperature of source waters may change, only after forecast issue. Rerun full physical transport with the same forcing, warmup and water. Reproduce the [prior source study](../delta_temp_cycles_20261230/routed.json) and compare identical thermometer readings through 332–334 hours, with the separate holding comparison on its common measured support. This uses the original regional weather treatment. The early restart methods and boundary changes are never combined.

## Private reproduction

Use revision `1f3d2a812` plus these files. Follow the [source setup](../delta_heat_sources_20261230/README.md) and [cycle study](../delta_temp_cycles_20261230/README.md). W holds the original six water histories. X holds the private September 18 case under `season/09-18`, the two weather archives and the previous source study outputs under `heatsources`. REF is the earlier immutable thermometer archive. OUT must be a fresh private directory. Use the project Python environment, native solver, NumPy, SciPy and trusted caches only.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_flux_20261230"
export PYTHONPATH="$V/delta_heat_sources_20261230:$V/delta_temp_cycles_20261230:$V/delta_light_20261230:$PWD/python:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir -p "$OUT/river"
python "$H/checks.py" -v
for day in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
  python "$H/directed.py" "$day" "$W" "$X" "$OUT" "$REF"
  python "$H/river.py" "$day" "$W" "$X" "$REF" "$OUT/river"
done
python "$H/verify_flux.py" "$OUT" "$REF"
python "$H/imports.py" "$W" "$X" "$REF" "$OUT"
python "$H/anchor.py" "$W" "$X" "$REF" "$OUT"
python "$H/river.py" verify "$OUT/river" "$REF" > "$OUT/river.json"
for result in initialization imports anchor river
do
  cmp "$OUT/$result.json" "$H/$result.json"
done
```
