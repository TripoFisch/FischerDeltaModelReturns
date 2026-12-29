# Can a second CDEC code recover salinity evidence at Beldon Landing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-beldon-ec-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Beldon Landing had a current conductivity record under sensor 324. All 1,919 common event and hourly observations matched. The original simulation lost to holding the latest observed value on four of six starts.

## Question

Does station BDL publish modern specific conductance as sensor 324, and what do those readings show about the existing model?

## Method

Check both event and hourly support against the verified station code and units. Look for the same sensor across the fixed 43 sites. Verify by matching clocks and flags with the existing archive.

Compare existing predictions with the alternate record only after all candidate choices are fixed. Show spike screening, sensor sensitivity and a separate post-hoc last-reading comparison.

## Measured

Current observations, shared support, data quality counts, EC RMSE, MAE, bias and individual reading sensitivity. Preserve all unsupported comparisons.

## Results

Of the 43 station identifiers queried across six periods, only Beldon returned data under sensor 324. Its card lists specific conductance at 25 °C in µS/cm. None of those six windows provided an overlapping sensor 100 measurement at the same location.

The quality screen retained 7,839 quarter-hourly and 1,921 hourly comparisons. The unmodified mean conductivity RMSE was 2,299 µS/cm, mean absolute error 1,941 and signed bias +921. Retrospectively holding the last valid reading gave 1,992. No arrival-time record establishes its availability at issue.

Applying the actual seasonal gate regime lowered mean error to 1,699 µS/cm and improved five starts. Replaying the full set of operating panels gave 1,721 and improved all six. These directions survived the ±3% reading and single-point sensitivity checks. The hourly means were 1,682 and 1,701 against 2,290 for the control.

The seasonal replay reduced second-week error from 2,615 to 1,662 and day-14 error from 3,244 to 1,860 µS/cm. It still beat holding on only two of six full windows. Larger improvements on a few dates can reduce the average without winning most comparisons.

Bend losses alone lowered full-period error to 2,269 µS/cm. The two island layouts gave 2,277 and 2,248. None improved the six-date average on day 14. The seasonal gate log had a larger effect here.

## Physics

The station card and paired observations support using this specific-conductance record as a distinct diagnostic. Direct equivalence to sensor 100 is unverified. Gate operation affects the supply of salt at this location.

## Prediction

These same six historical starts acquired an additional verification site. Future gate events entered the best retrospective comparisons and no matching DSM2 prediction was verified at this site.

## Decision

Retain the station-specific supplemental evidence. Do not substitute 324 silently for other sensors or alter the original matched scores. A separate data-ingestion decision needs provenance and delivery checks.

## Limitations

Newly retrieved observations can have later corrections and are never given to initialization. Comparability of the two CDEC codes and receipt times must be tested independently.

## Reproduction

Use recheck-guide.md and pressure-guide.md. Run beldon_check.py all after the pressure extensions to keep incomplete alternatives restricted to dates actually modeled.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified the additional sensor and compared frozen operation, sensor and pressure alternatives. Preserved the original 43-site benchmark, initial supplemental results and complete follow-up.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-beldon-ec-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-beldon-ec-20261229.json)
