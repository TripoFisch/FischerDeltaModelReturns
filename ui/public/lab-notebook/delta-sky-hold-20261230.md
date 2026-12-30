# Was a held weather reading actually available at issue time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-hold-20261230.html) · Weather and runoff · 2026-12-30 · completed

The frozen issue store supported no fair comparison with holding recent weather readings.

## Question

Can the forecast error be compared with holding then-available station readings constant?

## Method

Use only the approved, frozen issue store and the same six exact origins. Take the latest reading per configured station up to issue, at most 90 minutes old, requiring a known positive retrieval timestamp no later than the issue. Resolve shared timestamps as in Delta weather. Compare the regional mean of at least two contemporaneous station readings with the forecast on identical future six-hour verification targets from the truth study.

## Measured

Report support lost to late retrieval, stale readings, absent fields and target gaps. Require at least two of the same stations in the forecast-time baseline and at verification. Compare errors for identically matched station means. Never substitute observations from a later retrieval.

## Results

Across 96 combinations of station, field and issue, 19 had no recent readings. The remaining combinations supplied 221 candidate field readings within 90 minutes.

Zero of the 221 candidates had a confirmed retrieval by issue time. All 24 field and issue comparisons had zero eligible stations.

## Physics

Observation time alone cannot establish whether a forecast had access to the reading.

## Prediction

Historical weather experiment only. No issued Sturgeon water forecast comparison or score change.

## Decision

Withhold the hold comparison. Preserve dated snapshots prospectively for future comparisons.

## Limitations

Missing proof of retrieval says nothing about actual weather or how well a hold would have done.

This diagnostic uses only the six opened issues. No protected observations were opened.

## Reproduction

Run hold.py with the separate approved issue and reference stores. Inspect each station receipt and matched sample count.

The replay guide lists source URLs and commands. The verification receipt covers ten reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-hold-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-hold-20261230.json)
