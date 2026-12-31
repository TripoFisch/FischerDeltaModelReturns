# The clocks on a river forecast

A provider issue time and the time the local collector actually obtained the file can differ. The model origin can also precede the end of data collection. The archived issued forecast remains the evidence for historical scoring. A new reconstruction using revised gauge values must be labeled as such.

## Operational boundary

The California Nevada River Forecast Center adapter now checks the forecast's own issue before storing a newly downloaded ZIP. For every new archived file it writes an adjacent receipt containing the group, issue, local arrival time and SHA-256 of those bytes. Repeated collection of the same bytes preserves the earlier receipt. Writing the receipt before replacing the ZIP means an interrupted replacement leaves either the original pair or a mismatch. A mismatch is ineligible. The existing retention window covers both files. No receipt is backdated for an old file.

The hindcast reader skips inappropriate, damaged and mislabeled issues. It may use a legacy forecast label when no receipt exists. For a stricter test, call `fdmr_adapters.cnrfc.river_forecast(..., require_receipt=True)`. This excludes legacy archives and requires availability by the origin. The raw archive accessor alone is not a station forecast parser. For a separate collection deadline on a live series use `live_series(..., available_by=collection_deadline)`. This returns only a tagged issue recorded in time. It cannot reconstruct a previous value overwritten by a later revision.

The default current forecast uses the latest eligible tagged series collected before publication. A nominal start time alone is not its collection deadline. Ordinary hindcasts may still include later corrections to measured inputs. They are unsuitable as proof of an as-issued forecast.

## Reproduction

Use the December 31 00 UTC private snapshot. Run from the model repository with its Python environment, with `python` on PYTHONPATH. The comparison code loads the earlier trusted source shown here. Use a new writable directory for output.

```sh
study=tools/validation/river_issue_identity_20261231
git show 5cd053e6479aef86836969e7e7980d6aa7c16502:python/fdmr_adapters/cnrfc.py > "$OUT/previous.py"
python "$study/audit_issues.py" "$STORE/cnrfc-issues" "$OUT/inventory.json"
python "$study/same_values.py" "$STORE/cnrfc-issues" "$OUT/previous.py" "$OUT/compare.json"
python -m pytest -q python/tests/test_cnrfc_receipt.py python/tests/test_cnrfc.py python/tests/test_hindcast_forecast.py python/tests/test_ledger.py python/tests/test_feather_forcing.py
```

The archive reports contain group counts and digests. They do not distribute any provider series. Tests use synthetic arrival times and isolated temporary stores. A correct label on this archive does not prove that any historical run received the file at the time of issue.