# How independent are the apparent gauge checks at Gridley?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-lineage-20261229.html) · Feather release accounting · 2026-12-29 · completed

The alternative Gridley products largely repeat the same sensor information.

## Question

Can a published daily operator release support or contradict the hourly total without confusing derived measurements for independent instruments?

## Method

Collect daily THA 85 and GRL 41 only for the prior summer windows, alternate hourly GRL 1 and 20 plus original battery 14 for June 2026, and hourly THA CSV during the June 2023 anomaly. Verify all source clocks, occurrence counts, daily window conventions, quality flags and DWR measurement lineage. Keep agency summaries and alternative formats separate from independent gauges.

## Measured

Require source documentation and exact units before comparison. Never count a computed discharge, hourly aggregate or daily average as independent evidence of stage correctness.

## Results

All 470 overlapping hourly flow and stage reports matched their exact event endpoints. Both the stage and battery data also disappeared during the 195-hour outage. The June 2023 Thermalito CSV matched all 693 supported JSON values after shifting the printed time back an hour.

During June 15–21, 2023 the reported daily release differed by 2,771 cfs on average from the hourly total and by 66 cfs from the sum. But June 21–24, 2026 repeated 2,521 cfs in daily reports while both hourly sources were near 5,000.

## Physics

Multiple formats, time averages and a rating-derived flow do not create independent hydraulic observations.

## Prediction

Archive clock agreement at one request does not establish the reporting time of every sensor.

## Decision

Document the source relationships, keep the alternate clock stress and preserve the existing adapter.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-lineage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-lineage-20261229.json)
