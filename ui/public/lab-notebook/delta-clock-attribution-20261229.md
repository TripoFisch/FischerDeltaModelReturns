# Which conductivity clocks feed the six replays?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-attribution-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Every archived conductivity reading reproduced on the existing JSON time basis. One series was absent throughout, and 17 more were missing at the last start.

## Question

A daylight-saving discontinuity in some water-level archives may have been inherited by EC forecasts. Does the observation archive actually use those clocks?

## Method

Inspect ingestion code, package definitions and the identities of the 43 observed series. Use only existing six-period records and pre-issue histories. Catalogue CDEC versus other sources, handling of DST gaps and UTC datetimes, duplicates, provider unit and offset rules and the overlapping values confirmed against agency receipts. Verify excluded prediction data and station mapping. Compare the eight CDEC/QUAL pairs and 43-station EC bundle on common values.

## Measured

Changing timestamps on a different quantity or API requires independent proof. Do not correct forecasts using peak timing or a good fit. Treat an unresolved timestamp as timing uncertainty, retain both directions for sensitivity, and quarantine any observation whose possible timestamps straddle the issue.

## Results

All 43 configured locations use CDEC event conductivity. The originally available 35 possible inputs and eight excluded targets matched the source configuration. Exact quarter-hour targets and the archived last readings were reproduced, including missing values.

BDL had no stored series in either package. The November 19 package contained only 25 of the 43 configured gauges. The available readings passed the five-minute alignment checks.

Independent supplier checks found a seasonal difference between CDEC CSV and JSON labels for the same measurement. The JSON service is the source used here.

## Physics

Apparent agreement with a tide after shifting a time label cannot establish the true clock of a measuring device. Independent delivery comparisons support retaining JSON labels.

## Prediction

Reconstruction verified the source and clock identity. No forecast was changed.

## Decision

Keep the current JSON time conversion. Treat CSV as a separate interface. Retain the site-level availability report before judging scores.

## Limitations

The archive contains latest revisions. A measurement timestamp does not certify when that reading could have reached a forecast system.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-attribution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-clock-attribution-20261229.json)
