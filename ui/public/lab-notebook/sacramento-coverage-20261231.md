# How much of week two has Sacramento river or weather guidance?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-coverage-20261231.html) · Forecast scoring · 2026-12-31 · completed

The December 31 snapshot preserves one timely Freeport forecast covering 60 of 168 hours in week two. It leaves 108 hours beyond its horizon. The older November package cannot establish a timely issue for the storm comparison.

## Question

Do the historical and current snapshots independently preserve timely guidance through two weeks?

## Method

Use timestamp and station metadata only. Check the 19 November noon UTC historical start through +332 hours and a separate 31 December midnight UTC snapshot through +336. Do not read numerical forecast or measurement values.

Check the Lower and Upper Sacramento product names and row clocks. For Freeport and five configured airport weather grids distinguish stored target positions, nonfuture issue labels, timely local writes and one coherent eligible issue.

Check the two specified folders for evidence of separately archived precipitation ensembles. Separate configuration support from actual delivery.

## Measured

Hourly target positions, issue labels and receipt times at five airport grids and the Freeport flow point, including remaining week-two coverage for a single qualifying issue.

## Results

The November store retained positions from 15 later Freeport issue labels and up to 38 weather labels per parameter. Neither the river nor any of 30 weather series had a qualifying issue and receipt by the historical cutoff.

The December snapshot had one Freeport issue at December 30 18:00 UTC written at 22:20:49 UTC. Its 228 target hours included lead hours 169 through 228. That is 35.7% of week two. The remaining 108 hours are four and a half days.

Both Sacramento product archives had 51 candidate filenames by the cutoff. The latest files had matching labels and the same 228-hour remaining clock. ZIP filenames alone cannot prove delivery. Only the Freeport station table was independently checked for a matching timely write.

Weather labels across the five airport grids were earlier than midnight, but their retained local writes occurred at about 02:21 UTC. Temperature and dew point reached +168 hours. Wind reached +170, and precipitation and cloud cover +173. None of these versions satisfied the strict midnight receipt screen.

Neither folder had a separate GEFS directory or series name in the station store. That finding is limited to the comparison folders.

## Physics

A river forecast and a local weather prediction are different inputs. A separate precipitation ensemble can support runoff only when the model receives and routes it. Extending the forecast clock alone does not deliver additional freshwater information.

## Prediction

The December clock verifies some potential week-two guidance. It cannot recover the November issue or confirm that every forecast value was populated, valid or actually applied.

## Decision

Carry the issue, receipt, last usable target and fallback start into the run record for each input. Retain the separate weather archive and keep testing against future observations beyond each provider's horizon.

## Limitations

Midnight is a strict test cutoff, not necessarily the actual collection or release deadline. A later launch could use additional data. Revised records may have overwritten earlier timely versions.

The audit uses metadata only. Absence of a weather product from these snapshots does not establish its absence from production or another machine.

## Reproduction

Run sac_coverage.py on the two fixed metadata sources, then without arguments to check coverage.json. See reproduction.md for the source permissions and time conventions.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Carry the issue, receipt, last usable target and fallback start into the run record for each input. Retain the separate weather archive and keep testing against future observations beyond each provider's horizon.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-coverage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-coverage-20261231.json)
