# Forecasting the water level with a single pressure forecast

The initial experiment carried today's pressure into the future. That helped briefly. Here each run knows an approaching weather system through one previously initialized ECMWF IFS forecast. The primary pressure correction improved 14-day water-level RMS at Martinez in both sample periods. The correction also transferred to all three companion gauges. It qualifies for a fresh prospective trial.

## What changed

The previous [seven-day tide fit](../delta_pressure_tide_20261231/README.md) already carries a mean weather effect. Adding the entire atmospheric response again would count part of it twice. Estimate the anomaly by taking hourly mean sea-level pressure from one forecast, interpolating it to quarter hours and subtracting the preceding seven-day measured mean. In metres, equilibrium elevation equals this anomaly in hectopascals multiplied by −100 and divided by 1025 kg/m³ and 9.80665 m/s². Remove the correction at issue with the same linear 24-hour blend used for the tide. This preserves the initial level.

The direct pressure response was the primary test. Two secondary trials allow a six-hour exponential response to the same pressure trace or linearly reduce its correction to zero over the second week. The latter two cannot be selected by the primary test. All input and comparison conventions follow the earlier pressure study.

## Out-of-sample and transfer results

Each entry below averages 14-day, site-specific RMS error in centimetres. Timing and bias remain in [the individual scores](errors.csv). The rows in a pair share exactly the same valid observations. The companion stations test the approach on their respective local astronomical tides.

| Interval and gauge | Starts | Original tide | Direct pressure | Improved starts | Six-hour response | Second-week taper |
|---|---:|---:|---:|---:|---:|---:|
| 2025 Martinez | 10 | 11.07 | 10.38 | 6 | 10.27 | 10.43 |
| Early 2026 Martinez | 16 | 9.17 | 8.09 | 12 | 8.02 | 8.21 |
| Early 2026 Port Chicago | 14 | 9.01 | 8.33 | 10 | 8.28 | 8.42 |
| Early 2026 Richmond | 16 | 7.51 | 6.82 | 13 | 6.77 | 6.93 |
| Early 2026 San Francisco | 16 | 6.80 | 6.06 | 9 | 5.98 | 6.04 |

The 2025 checks were held out from earlier work. They use the first day of every month at 12 UTC, with ten supported starts. June lacked a valid cutoff and the December pressure record was unavailable. The worst increase in Martinez 14-day RMS was 1.20 cm. Mean day-one error fell from 5.98 to 5.62 cm, first-week error from 9.22 to 8.14 cm and second-week error from 12.39 to 11.91 cm. Forecast pressure itself missed by 3.30 hPa versus 4.73 hPa for holding the last pressure at the nine starts with sufficient subsequent pressure readings.

The sixteen earlier 2026 fortnightly starts and six later cases were known from previous work. They are tests of transfer and known challenges. At Martinez in early 2026, first-week RMS fell from 8.89 to 7.63 cm and second-week RMS from 9.19 to 8.35 cm. First-day data were sufficient for 15 comparisons. The six late starts had a mean change from 9.97 to 9.13 cm despite only three improving. Results against carrying the last pressure forward are separate in [the paired records](summary.json). Compare on the supported dates only.

Weather source matters. Substitution of GFS on nine early 2026 dates reduced full Martinez RMS from 8.59 to 8.34 cm and Port Chicago from 8.79 to 8.40 cm. Richmond worsened from 7.13 to 7.40 cm and San Francisco from 6.31 to 6.33 cm. Do not silently substitute one provider for another.

## What happens farther upriver

For the November 19 challenge, only the predicted incoming tide changed after issue. Mean of the six southern gauge RMS errors fell from 1.041 to 0.946 feet. Sugar Cut flow RMS fell from 201.43 to 197.37 cubic feet per second. Stage still led by 64.1 minutes and flow by 80.8 minutes at Sugar Cut. The [three hydraulic checks](propagation.json) reproduce every original water state through the issue. Maximum relative continuity errors remained below 0.000001. The external forcing differs from the old DSM2 forcing, precluding a direct competitor claim.

## Sources, uncertainty and reproduction

* Weather forecasts courtesy of [Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api), based on ECMWF IFS and NOAA GFS. The archived pressure forecasts were interpolated in time and converted to an elevation perturbation here. See [provider terms](https://open-meteo.com/en/terms) for data attribution and service access. These requests were made for the research comparison only.
* [NOAA CO-OPS](https://api.tidesandcurrents.noaa.gov/api/prod/) provided tide predictions, measured pressure and companion water levels. [California DWR CDEC](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=MRZ) supplied the Martinez stage. The same event record was required in JSON on fixed Pacific standard time and CSV on the Pacific civil clock. Ambiguous clock, missing, conflicting, flagged and 12-hour plateau observations do not count.
* Each weather request names one model and one 00 or 12 UTC initialization at least 12 hours earlier. A grid point must be within 40 km with all hours of the forecast present. The archive includes retrospective runs and can return interpolated weather fields. Time of initialization is distinct from actual availability. The provider archive and observations were obtained later. They cannot prove contemporaneous delivery. The GFS October 18 request had no usable weather horizon. The study has 152 complete input sets among 160 attempted model, site and issue combinations.
* [Source receipts](sources.json) cover 97 retrievals. The [forecast lock](weather-lock.json) retains the pressure run, grid, timestamp, input support and forecast hashes. Removing every later gauge and pressure observation reproduces each experimental trace exactly. No later pressure measurements enter the forcing. The public trial needs a new receipt before any target is eligible.

Use the historical environment and private data paths in the preceding study. Each command runs independently. The fresh-retrieval step is for replicates only. Preserve originals when verifying the earlier evidence.

1. `python initialized.py WORK/raw` requests the registered archive in a new directory. Verify the saved source hashes.
2. `python weather_lock.py STORE PRIOR WORK/raw WORK/lock` builds each future trace and records its hashes. `PRIOR` is the earlier pressure experiment's private directory.
3. `python grade.py STORE PRIOR WORK/raw WORK/lock WORK/results` evaluates the saved issue records. The rows store metres and the summary records the dates omitted from each score window.
4. `python propagation.py ARM STORE INPUTS SUGAR PHASE BARRIER PRIOR WORK` runs the direct, delayed and fade arms separately. Then use `downstream` as the final argument in the ARM position. No operational service uses these scripts.
