# Does Gridley stage support the unusually high reported discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-stage-20261229.html) · Feather release accounting · 2026-12-29 · completed

The unusual Gridley discharge in June 2026 followed a long gap and two abrupt level changes.

## Question

Do the previously reported flow errors coincide with a rating change, station outage, real water-level shift or another release?

## Method

Compare measured stage and flow on matched quarters and hours. Estimate a rising and falling flow relation and cross-season rating shifts on pre-existing readings, detect isolated spikes and persistent steps. Audit measurement support explicitly during the June 2026 high-flow dates. Compare downstream Boyd’s Landing only as a confounded indicator beyond tributaries.

## Measured

Require contemporaneous stage and flow before diagnosing any apparent rating change. Neither flow inferred from the same stage nor a separate downstream site proves a fault.

## Results

Gridley lost 195 consecutive whole hours, then the first two available quarters differed by 2.19 ft. A separate June 23 outage lasted 11 hours. June 24 brought a 1.04 ft decrease in 15 minutes.

The 2026 rating difference relative to the older stage lookup averaged +2.93 m³/s on 5,416 quarter-hours inside previous support. A changed rating alone does not explain the much larger discharge discrepancy.

## Physics

The relationship between the reported stage and computed flow is informative about the rating. It cannot independently confirm the level.

## Prediction

The release and gauge disagreement remains in the error scores. No future input or inferred stage offset was used for a forecast.

## Decision

Retain the raw measurements and seek an independent nearby water-level or river-width comparison.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-stage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-stage-20261229.json)
