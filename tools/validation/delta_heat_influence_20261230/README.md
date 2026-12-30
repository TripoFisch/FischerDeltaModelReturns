# When should a water thermometer influence upstream water?

The [registered study](plan.md) follows an [early thermal reconstruction](../delta_heat_flux_20261230/README.md) that improved the temperature of the water at forecast issue. The earlier result did not establish that later forecasts improved. This study follows the same water through the end of each forecast. All seven cases are retrospective development runs. The thermometer archive was retrieved later.

## What a reader can check

Run from the project root using standard Python with assertions enabled.

```sh
python -I tools/validation/delta_heat_influence_20261230/validate.py
```

The validator compares the [reported scores](results.json) to the previous controls. It checks station exclusions, time limits, update weights, heat budgets, error calculations and safeguards. Raw measurement series and hydraulic archives are private. The control water, station clocks and assigned inlet temperatures remain the same throughout.

## How the update works

Start from the original water. At each supported station, compare valid measured temperature with the modeled channel mean at the same quarter hours during the initial 25 hours of warmup. Keep the [prior eligibility rules](../delta_thermal_memory_20261230/memory.py). A donor needs at least 48 readings, a span of at least 16 hours and a newest reading at most four hours old. Only this initial interval informs the early update.

Let *d* be the mean of measured minus modeled water temperature for a donor. Define consistency *q* as the square of this mean divided by the mean of the squared differences. Set *q* to zero if every difference is zero. It lies between zero and one. A persistent offset has weight near one. Opposing offsets within the tidal day can cancel. A steady but biased thermometer could also receive a high weight.

At each end of the model channel, total water arriving and departing separately over the same 25 hours. The reversible rate is the smaller of the two mean rates at that end. Subtract the sum of reversible rates from the incoming rate, with a floor at zero. Call this remaining rate *Q* in m³/s. The fraction retained over the interval is modeled as exp(−*Q* × 90,000 / *V*) where *V* is channel volume in m³ at restart. This completely mixed approximation ignores water exchanged during reversals. It is a deliberately simple limit on extrapolation from a passing parcel.

| Code | Change applied at the early restart |
| --- | --- |
| base | Original calculation, with a split verified against the uninterrupted control |
| U | Use the full measured difference and reproduce the previous upstream reconstruction |
| Q | Use the consistency weight times the measured difference |
| C | Estimate each donor using only the others. Blend that estimate with its own difference, assigning its own reading a direct weight of consistency times retention |
| W | Repeat C three times, withholding one western and one inland station together. Score each station only from the run that omitted its pair |

For C and W, each donor is removed in turn when inferring that donor's alternative value. At least two other donors must remain or the independent value defaults to zero. The [upstream inference](../delta_heat_flux_20261230/flow_map.py) uses the network's outgoing rates to distribute a downstream measurement over its possible sources. Repeat it once with all revised differences. Only the initialization uses this direction of inference. The physical solver carries heat forward on the original five-minute hydraulic clock. It does not run backward or modify an incoming boundary temperature.

Apply the update once to wet channels and pools. Record the energy change separately, check it against the water volume and temperature change, and keep the 3°C limit. Follow the original solver from hour 25 through the remaining six days of warmup and the supported forecast horizon, with no further thermometer updates. The release includes no new settings from this experiment.

## Measurements and interpretation

A reported bias is model minus measurement. Temperature errors are in °C. The sign convention for applying a correction is the opposite. Compare only valid quarter hours on the frozen station clock. The final warmup comparison uses the [original paired support](../delta_heat_sources_20261230/plan.md). The post-issue comparisons use the [same forecast controls](../delta_heat_flux_20261230/river.md). Measurement availability differs across windows. Each site contributes its own root mean square error. The regional score averages stations within a date and then dates equally. The common comparison uses only the same timestamps where holding the last thermometer value is possible. Error bars for individual instruments are unavailable.

The forecast safety checks use the original baseline. They require at least five date wins, lower errors after dropping each individual date, and no loss above 5% for any station mean, lead band or the September 18 Rio Vista forecast. Also require improvements at four station means and in both regions before and after issue, with no September 18 Rio Vista loss above 5% in the last warmup window. A method cannot clear the combined gate unless it passes with and without paired stations. Passing would justify independent testing only.

## Private reproduction

Use revision `ac202514a` plus this folder, the corrected native module built from that revision, the original project Python dependencies and assertions enabled. Follow the [earlier research setup](../delta_heat_flux_20261230/README.md). W contains the original water archives. X contains the September case in `season/09-18` and the prior directional runs in `heatflux`. REF is the verified read-only gauge archive. NATIVE is the directory containing the corrected native package, and OUT is a fresh private directory. Use trusted caches only.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_influence_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_flux_20261230:$V/delta_heat_sources_20261230:$V/delta_temp_cycles_20261230:$V/delta_light_20261230:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:$PWD/python:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir -p "$OUT"
python "$H/checks.py" -v
python "$H/restart.py" "$W" "$X" "$REF" "$OUT"
python "$H/score.py" "$OUT" "$REF"
cmp "$H/results.json" "$OUT/results.json"
```

If an interrupted batch has stopped, run `resume.py` with the same four arguments as `restart.py` to fill missing private cases. It checks existing array digests before resuming. The optional `--available` argument on the scoring command writes a preliminary `available.json` before the withheld calculations are complete. A preliminary comparison cannot satisfy the combined gate.
