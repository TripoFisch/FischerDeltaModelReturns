# Two Delta forecast comparisons per day

The Delta report and the watershed observation report now select the first eligible publication per location, measurement and UTC half day. The paired report also requires an issued DSM2 value at the same target time with the identical observation. The two reports can therefore have different sample counts. A separate comparison with holding a recent reading requires a verified starting value.

## Selection and checks

The retrospective audit uses the original [complete-fortnight matcher](../forecast_horizons/score.py) and the [earlier daily report](../forecast_evidence_20261231/README.md). Each forecast pair must have the same network reference, issue clock and publication time. Both predictions have to precede the target and the measured reading. The date count for the error interval uses publication dates and still requires five different dates. A pair of launches on the same date gives two starts and one date.

The 30-day window ends at 00 UTC on 31 December 2026. A launch must be at least 14 days old. The first eligible launch in each 12-hour window is selected before requiring at least one measured forecast target on each of the fourteen lead days. This does not guarantee a gauge observation exactly 336 hours after publication. No later run fills gaps for an earlier one.

The [daily table](daily.csv) gives median gauge errors and counts. The [gauge table](stations.csv) lists issue times and outcomes. The [coverage check](audit.csv) lists the separate publication times. Distinct observations are counted separately at each gauge and lead day. Repeated forecast comparisons do not create new observations. The [machine-readable report](paired-12h.json) includes the actual release times and the number of starts per gauge.

## Reproduction

Use the runner environment, the immutable 00 UTC scoring snapshot and the repository root. Keep the audit and routine scoring paths separate. Both require fresh output paths. The full audit checks the original daily JSON and its additional station CSV fields, while routine scoring uses the bounded reach query.

```sh
q=tools/validation/delta_halfday_20261231
export PYTHONPATH="python:tools/validation:$q"
python -m pytest -q "$q/test_slots.py" python/tests/test_contest.py
python "$q/audit_slots.py" "$store" "$audit"
python "$q/publish_halfday.py" "$store" "$routine" --as-of 2026-12-31T00:00:00Z
cmp "$routine/sturgeon-dsm2.json" "$q/paired-12h.json"
```

The audit writes a diagnostic comparison in the old field layout before adding publication metadata. The routine output provides distinct start and date counts. A later cutoff requires an updated measurement snapshot. The retained report is a historical comparison, not a score for a version that ran later.
