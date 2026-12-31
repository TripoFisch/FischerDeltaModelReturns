# Can pressure and salt be forecast with only the readings already received?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-receipts-20261231.html) · Bay and coastal interfaces · 2026-12-31 · running

Before the first target reading, we recorded 14 days of predictions for 12 USGS sensors and four PORTS instruments. Alcatraz was withheld for inadequate coverage.

## Question

Do the pressure and current gains from the earlier reconstruction survive a real forecast cutoff?

## Method

Keep one independent set of USGS station and density predictions using the preceding week of inputs. Reject measurements or receipts after 05:00 UTC. Preserve the original controls, the four-tide fit and the bounded alternative.

Use the published 01:15 UTC Sturgeon Bay currents as an independent fixed transport target. Distribute that transport across two depth classes and two vertical layers under a set of sealed pressure forecasts. Test the primary bins of four PORTS instruments with exact geometry and a doubled-width check.

## Measured

Score specific conductance, water temperature and density differences separately, with one quarter-hourly forecast per instrument and method. Check each day and require fourteen eligible days for the whole period.

Score current vectors on the two-hour clock and vertical differences only where measured. Separate the time with direct source support from the later extension. No direct NOAA comparison is available.

## Results

At 05:06:33 UTC the independent 06:00 UTC sensor forecast was sealed for 12 USGS instruments. Alcatraz had only 357 paired readings in the previous week and was withheld. The seaward-gradient pair there is N/A. The separate Pier 17 to Richmond test is exploratory.

The four PORTS sites each have 168 predicted vectors per method sealed at 05:08:24 UTC. Exact replay reproduced both numerical records in memory. Corrupt payloads, premature scoring and deployment changes failed the controls as expected.

The first full day becomes eligible on 1 January 2027 at 06:03 UTC and the fourteen-day period on 14 January at 06:03 UTC. No accuracy result is available at registration.

## Physics

The pressure alternatives preserved the prescribed transport to within the predeclared tolerance. This is an implementation check only.

## Prediction

The two private prediction records have independent digests and await the observed targets.

## Decision

Keep the current public model. Compare the predictions on future observations without changing this issue.

## Limitations

The missing Alcatraz readings rule out the primary Southampton pressure pair. A separate Pier 17 sensitivity cannot replace it. Neither the Martinez horizontal profiler nor the remote Oakland gradient validates local vertical salt structure.

The historical Sturgeon field combines a corrected NOAA input and a model extension. An unmodified NOAA forecast was unavailable for a matched contest.

## Reproduction

The study README gives the immutable input checks and the commands for later observations. The numerical locks remain private and all public evidence consists of methods and receipts.

## Record history

- 2026-12-31 · Registered the sensor and pressure predictions before the forecast window.
- 2026-12-31 · Sealed sensors and registered current predictions before the first test measurement.
- 2026-12-31 · Sealed the velocity experiment at 05:08:24 UTC and validated the archived prediction hashes, elapsed-time checks and common observation support.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-receipts-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-pressure-receipts-20261231.json)
