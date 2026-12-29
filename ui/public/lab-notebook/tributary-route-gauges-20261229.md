# Can we verify the same pulse farther down the Sacramento?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-gauges-20261229.html) · Tributary routing · 2026-12-29 · completed

The three mainstem points line up. Continuous records at the nearby bypasses are much more limited.

## Question

Which archived mainstem and bypass discharges match the NOAA points and the nominal forecast hours?

## Method

Use the California Water Boards crosswalk and CDEC historical station metadata. Test discharge at Bend Bridge, Colusa and Wilkins Slough and look for the Moulton, Colusa and Tisdale diversions. Check Cow, Cottonwood, Battle, Clear and Keswick for equivalent upper support. Test clock labels against the preceding on-hour benchmark where overlapping. Compare only genuine station matches. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Require at least 18 valid hourly readings per PST daily mean in winter windows and an actual unit match. Preserve all readings and flags. If hourly coverage is absent try event reports at the nominal clock, then an independently labelled daily estimate for model history only. Exclude unresolved matches and do not impute dry weirs. Supplemental discharge extractions wait until the candidate lock.

## Results

The California station table maps Bend, Colusa and Wilkins Slough to the same river points as the issued forecasts. At Bend 409 overlapping CDEC and USGS hourly readings differed by 0.96 m³/s on average in November 2024.

Six supplemental issues had current readings, but four had gaps in the preceding 14 days and three calendar days of future mainstem data were unsupported across the six issues. Weir observations covered only parts of the high-water events.

## Physics

The on-hour overlaps support the standard-time clock. Gaps in discharge reporting outside spill periods cannot prove a dry structure.

## Prediction

Score the original matched support and separately test event-hour and earlier daily observation recovery. No target may be replaced with a daily estimate.

## Decision

Retain the explicit missing intervals and original site definitions. No transfer from a neighboring gauge.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-gauges-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-gauges-20261229.json)
