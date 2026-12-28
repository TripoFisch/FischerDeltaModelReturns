# How far does the archived river ensemble really reach?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/2026-12-03-hefs-river-ensemble.html) · Forecast verification · 2026-12-03 · completed

The archived HEFS traces provide useful uncertainty experiments, but lower-river support ends before day 14 and river/weather member identities are not jointly established.

## Question

Can archived HEFS members drive and verify a coherent fourteen-day Sacramento forecast?

## Method

Replayed the November 19 12:00 UTC HEFS issue with 44 positional members, raw forecasts, free routing and a 24-hour initial-offset routing case.

Kept the same member roster and matched observations across comparisons. Truncated handoff support where required downstream boundaries were unavailable.

Audited native CSV identity against provider documentation; retained conflicting historical-year documentation instead of assigning invented years or matching member numbers to GEFS.

## Measured

Native and routed support horizons, matched CRPS, interval coverage, threshold Brier scores and deterministic summaries. Separated source Last-Modified evidence from actual local receipt.

## Results

Upper Sacramento gauges reached nominal hour 336, but the Lower Sacramento archive stopped at hour 264. After routing and support checks the coupled handoff reached hour 252.

At nominal day 14, raw upper HEFS beat persistence in CRPS at Bend Bridge and Colusa and lost at Wilkins Slough. Intervals were broad and the initial-offset routing barely changed scores.

## Physics

Preserves coherent river-member ordering and makes missing support explicit. It does not establish joint river/weather consistency.

## Prediction

Partial and mixed evidence only; the coupled fourteen-day river forecast is not validated.

## Decision

Retain the ensemble experiment and provenance safeguards. Resolve lower-boundary duration and documented weather/river dependence before claiming a coupled fourteen-day outlook.

## Limitations

No measured particle/spill arrival validation is implied by discharge ensemble scores.

Member positions do not prove historical-year identity or correspond to GEFS member numbers.

Archive retrieval after the event does not prove contemporary local availability.

## Reproduction

Run tools/validation/hefs_sacramento/run.py with the retained selected-archives.json and observation snapshot; choose availability policy explicitly as documented.

## Record history

- 2026-12-04 · Retrospective notebook write-up from the existing report and retained evidence. The experiment date and any original frozen declarations are separate from this write-up; no new run is claimed.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/2026-12-03-hefs-river-ensemble.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/2026-12-03-hefs-river-ensemble.json)
