# A pressure trial with a real receipt clock

This is a research issue, separate from Sturgeon's public forecasts. The water-level control, direct pressure response and six-hour storage response are locked through January 14 at 06:00 UTC. Results are pending.

## Which observations can count?

The analysis cutoff was December 31 at 06:00 UTC. All six files arrived between 07:06:50 and 07:06:54 UTC. They include the December 30 12 UTC ECMWF IFS and GFS runs, astronomical predictions, previous pressure and two encodings of the measured river level. The [input receipts](issue-inputs.json) record every requested interval and server date. None of the observed histories extends beyond the cutoff.

The [lock](future-lock.json) was written at **07:08:04 UTC**, 68 minutes after the nominal cutoff. Only targets strictly after the lock qualify. The first is 07:15 for water level and 07:30 for pressure. The remaining forecast span after sealing was 334 hours, 51 minutes and 56 seconds. Do not report these traces as a fully prospective fourteen-day issue.

The primary comparison is the direct response to ECMWF pressure versus the existing seven-day astronomical tide correction at Martinez. A six-hour water response and GFS forcing are separate sensitivities. Each weather series is interpolated to the original 15-minute tide clock. See the [historical transfer test](../delta_single_run_weather_20261231/README.md) for the physics, source attribution and input conventions. Weather data courtesy of [Open-Meteo](https://open-meteo.com/en/docs/single-runs-api), ECMWF and NOAA. The [CO-OPS service](https://api.tidesandcurrents.noaa.gov/api/prod/) and [California DWR](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=MRZ) provide the instrument histories.

## Guard behavior

The [isolated candidate](candidate.py) is a pure optional function. The caller checks the SHA-256 of every source and builds an explicit input contract. It validates station, datum, units, provider, observations, initialization, clock, complete hourly horizon, distance and availability before calculating a level change. Invalid or disabled calls return the original object. No network client, scheduler or public default changes. Signed raw stages take no implicit lower limit. The Martinez check explicitly retains the original zero threshold. Its lowest unmodified prediction here is above 0.53 m.

The [checks](checks.json) reproduce both original predictions and test 23 rejection paths per source. Missing inputs, incorrect stations, wrong datum or units, stale and future runs, observation-time leaks, gaps, invalid pressure and broken receipts preserve the original array. A stationary pressure trace makes no change. A 1 hPa increase lowers the equilibrium level by approximately 1 cm. A constant reference shift leaves the perturbation unchanged. Each issued direct trace matches the guard calculation to within 0.000000000001 m.

The pure helper expects a **verified** input contract. It cannot guarantee the truth of externally supplied station metadata or authenticate a fabricated receipt by itself. Retrieval, digest checks, matching run selection and provider access are separate responsibilities. This research path has no production dependency.

## Verification instructions

Use the pinned historical interpreter and the private study directory as WORK. Preserve the original files in `WORK/issue` and `WORK/sealed`. The [checks](exercise.py) verify the stored data. The acquisition and issue scripts are for separate trials, never for regenerating an issue after outcomes arrive.

Run `python afterwards.py WORK DAYS NEW_OUTPUT` after the following UTC times. Use a fresh output directory. The script refuses earlier access before creating the output. Each request is bounded by the first eligible target and the chosen nominal end.

| DAYS | Earliest accepted end, UTC | Required support |
|---:|---|---|
| 1 | January 1 2027 06:00 | 24 paired readings and at least 80% of nominal hours |
| 7 | January 7 2027 06:00 | Same, within this window |
| 14 | January 14 2027 06:00 | Same, within this window |

Use the actual receipt time in any report. Require matching CDEC event times in both encodings, with no flags or stuck sequences. Pressure comparisons use the measured half-hour coincidences. Missing support stays unscored. Keep one issue separate from any aggregate forecast assessment.
