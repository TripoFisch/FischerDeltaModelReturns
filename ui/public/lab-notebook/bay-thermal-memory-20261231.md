# Does the China Camp temperature error repeat with the sun or the tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-thermal-memory-20261231.html) · Forecast verification · 2026-12-31 · completed

A week of earlier gauge errors helped at six of eight eligible stations. The current store could not prove when China Camp values were first received.

## Question

Can earlier errors available before a new forecast reduce the station temperature mismatch without moving the problem to another reach?

## Method

Recover the most recent previous issue per station and observed time, restricted to day-one forecasts whose targets and matching readings precede the new cycle. Require the archived observation receipt by that cycle, with the same value. Evaluate only the mature issues as defined by the published scorecard in the 30 days ending 31 December at 00 UTC. Lock three estimators and one common support rule now.

* Mean error over 25 hours, fading over the next 25 hours. This tests short thermal memory.
* Median error over seven days carried forward. This tests a persistent difference between station and cell.
* Fit a mean with 24-hour and 12.4206-hour sine/cosine terms to seven days of errors and extend it through the horizon. Test repeatable daily heating and tidal exchange without importing later forecasts.

Require at least four distinct recent readings and at least 48 distinct prior readings spanning four days, with a full-rank design and condition number under 10. Keep the issued value where unavailable. Score China Camp first for temperature RMSE and both crossing errors, then all Bay and upstream stations and each forecast day for transfer. Report raw and common-support scores and changes by issue. Keep this study diagnostic. A candidate must lower both crossing errors at China Camp without worsening its temperature RMSE, area RMSE or day 14 RMSE before testing on independent conditions. Never use predicted fish presence as a target.

## Measured

Temperature RMSE, misses and extra windows between 11.9 and 21.9 °C, common support, lead day and site.

## Results

16 stations supplied 37,392 scored temperatures. Only 10,897 forecasts at eight stations had sufficient prior errors with timely receipts in the current observation table.

On common support, RMSE went from 0.619 °C to 0.587 with fading memory, 0.552 with the seven-day offset and 0.561 with heating and tides. Day 14 changed from 0.921 to 0.904 °C with the offset but 0.923 with heating and tides.

With no change where history was missing, overall RMSE moved from 0.798 to 0.784 °C with the offset. It helped six of eight eligible sites but hurt Alameda and slightly worsened the Feather River gauge.

China Camp had no eligible corrections. The current table records a 31 December fetch for early December readings. The store replaces that timestamp on refresh. It cannot establish which readings were available earlier.

## Physics

These local offsets are unresolved station differences. The test does not identify a tidal or heating cause.

## Prediction

The original question at China Camp remains open. Improvements on the subset do not transfer everywhere.

## Decision

Do not apply these corrections. Retrieve history from sealed baseline snapshots and retest without using later observations to choose an input.

## Limitations

December issues overlap. A fitted temperature error is not a hydraulic mechanism or evidence of animal presence.

## Reproduction

At the repository root with the runner installed, run python tools/validation/bay_thermal_memory_20261231/memory.py STORE OUTPUT.json against the 31 December archive. Run pytest on test_memory.py.

## Record history

- 2026-12-31 · Registered three corrections, one time rule and shared acceptance tests.
- 2026-12-31 · Measured coverage first, kept all three trials and rejected use at unsupported stations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-thermal-memory-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-thermal-memory-20261231.json)
