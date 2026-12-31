# Which forecast did the gauge test?

A release shown on a website can be newer than every forecast in the score. The only release we attach here comes from the matching archived Sturgeon publication. A missing, malformed or ambiguous receipt leaves a blank in the lookup table. No release is inferred from a file date.

## Reproduce

Use the same frozen ledger and observation snapshot as delta_halfday_20261231. From the repository root set PYTHONPATH to python and tools/validation. Use a new output folder.

```
q=tools/validation/delta_issue_editions_20261231
python -m pytest -q "$q/test_issue_editions.py"
python "$q/issue_editions.py" "$store" "$out" --as-of 2026-12-31T00:00:00Z
python "$q/count_versions.py" "$out/sturgeon-dsm2.json"
```

The operational report can use later completed half days. The count script checks only this experiment's dates and digest. Remove releaseByStart to reproduce the archived report. Preserve a dated archive even when a newer model improves a station assignment. In particular, the earlier assignment at Montezuma Slough remains part of the historical test.
