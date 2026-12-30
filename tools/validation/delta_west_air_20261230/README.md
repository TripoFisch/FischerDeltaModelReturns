# Western air cycles and surface heat

This is a sensitivity study of the temperature mismatch on September 18, 2026. Read the [registered protocol](plan.md). It asks whether using a different footprint for weather observations could eliminate a known error at Rio Vista. The additional September period is separate from the six earlier development dates. All were seen in prior work. This study does not establish prospective skill.

## Rechecking the evidence

Run the standard-library evidence check from the repository root with assertions enabled.

```sh
A=tools/validation/delta_west_air_20261230
python -I "$A/review.py"
```

Results use matched observations through the last genuine archived weather timestamp or earlier hydraulic end. Every station has equal weight within a period. Every period has equal weight in the six-start mean. The descriptive seven-start common-support line gives each start the same weight, including September 18. This line does not enter any acceptance rule. A held reading comparison always restricts all methods to sites with a usable measurement in the 25 hours up to issue.

The original water calculation is base. TL means local cloud and humidity cycles combined with archived forecast air, wind and travel-weighted starting temperatures. W adds the western surface weather contrast to TL. S uses Stockton's contrast. A uses only the western air temperature difference, allowing the dew point to be clipped at saturation. Errors are in °C and bias is predicted minus observed. Water and heat transfers in the transport budget use m³ °C. Exchange and adjustment values labeled J are in joules.

## Weather observations and scope

The [Delta configuration](../../../regions/sf-bay-delta/dsm2.toml) supplies the four station definitions. Sacramento Executive Airport, Stockton Metropolitan Airport and Travis Air Force Base are available through NOAA's hourly archive and the National Weather Service. Rush Ranch is an NDBC station with air temperature and dew point, without cloud cover. A missing station contributes no observations. It never enters a mean as zero.

Only observation timestamps in the seven days through issue are eligible. Duplicate airport reports use NWS after GHCNh. A valid earlier value can survive a later rejected duplicate. Flagged and out-of-range observations are discarded. Each UTC hour ending in that interval contributes one median per station. At least four days are required for a median in a given hour of the daily cycle. Frequencies are balanced first within a station, then between stations. The comparison uses the regional mean of available station medians at each hour. Contrasts are differences from that regional mean. An unsupported contrast contributes no change to the original weather. The receipt records how many of the 24 hours were supported for each field. Hourly contrasts are interpolated cyclically onto 15-minute forecast timestamps, with a one-hour transition at issue.

The earlier travel-weighted start uses every eligible water thermometer. Exact prior adjustment receipts and control station arrays must match. Only the surface component is swapped in the new experiments. The common forecast air for calculating agricultural drain temperatures, the solar geometry, water sources, flow, and wind all remain fixed in these sensitivity runs. The alternative exposure is common across the network. Replacing a whole region with one weather contrast is intentionally a strong test. No alternative was selected for one water gauge alone.

## Rebuilding with private inputs

Use the prior [joint replay](../delta_travel_sky_20261230/README.md) and [travel-time inputs](../delta_travel_heat_20261230/README.md). From the guest checkout used for the prior study, add this validation directory. Use the project solver, NumPy and SciPy, with assertions enabled. Never unpickle files from another source. Keep the raw station and solver arrays private.

- W contains the six prepared water controls.
- X contains the weather drivers, September hydraulic cache and the joint study's arrays under `travelsky`.
- PKG contains the frozen model input archive with the station weather series. REF is the independent verification database with the water observations. Their SHA-256 checks must match.
- M is an empty private work directory.

```sh
set -eu
V="$PWD/tools/validation"
A="$V/delta_west_air_20261230"
export PYTHONPATH="$PWD/python:$V/delta_thermal_memory_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$A/checks.py" -v
mkdir -p "$M"
for d in 09-18 11-19 10-18 11-02 08-19 09-03 10-03
do
    python "$A/surface.py" "$d" "$W" "$X" "$PKG/gauges.sqlite" "$M"
done
python "$A/assess.py" "$M" "$REF"
```

Compare `$M/results.json` with the saved results. The offline check verifies the numerical summaries and decision criteria. It cannot recompute the raw weather medians or assess the health of a sensor without the private inputs.
