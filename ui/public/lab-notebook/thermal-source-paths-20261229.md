# Which part of thermal error travels from the releases?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-paths-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

The Feather inherited more of its temperature error from the outlet. On the Sacramento the path was more important.

## Question

The locked temperature method beat holding last on average in each of eight comparisons. Station, day and clock checks were less consistent. An inaccurate inlet can contaminate heating estimates along a reach.

## Method

For matched source and downstream temperature days separate the error at the release from error in the downstream temperature minus source. Compute both energies and their signed cross term, checking their sum against the actual downstream mean square. Also compare held source and path terms, and retain all unmatched cases in the original scores. Report by year, calendar, gauge and lead group.

## Measured

Require squared-error decomposition within numerical precision. Separate paired diagnostics from the issued calculation. These are daily averages, without measured parcel travel or vertical profiles. Do not substitute a later measured inlet into any scored forecast.

## Results

For 2024 and 2026 summer starts, paired Feather source error was 0.762 and 0.925°C RMS, compared with 0.146 and 0.117°C in the downstream temperature difference.

The Sacramento release missed by 0.196 and 0.262°C, with path errors 0.348 and 0.407°C. Adding both squared components and their signed interaction reproduced the actual daily squared error.

## Physics

These are simultaneous gauge comparisons, without observations tracking individual parcels or their residence times.

## Prediction

This partitions the forecast error and introduces no new predictive model.

## Decision

Study thermal outlet operations on the Feather and path exposure on the Sacramento.

## Limitations

Post-challenge diagnosis using the original 2024 and 2026 comparisons. The primary results and model choices are already known. No new predictor, model selection, exclusions or changes to the original transfer test. The retrospective records lack gauge receipt times. Weather was archived at issue, hydrology is assessed at measurement time. No matching external issued 14-day water or discharge forecast.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-paths-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-paths-20261229.json)
