# Upper-river measurement and clock audit

This experiment asks how measurement uncertainty and clock assumptions affect
the unresolved Wilkins–Verona budget. It preserves the five prior April and
November [attribution windows](../river_budget_attribution/README.md), their
exact covered intervals and their signed boundary definitions. No source is
adjusted to close the residual, and no storage or geometry coefficient changes.

[plan.json](plan.json) was declared before new field-measurement retrieval or
sensitivity outcomes. SHA256:
`fa788686582a8f77df7661141a0b5defe9db769d87eb5dae6f4e65b10ad61142`.
These are reused accounting cases, not new independent forecast events.

## What the measurements can establish

The [source audit](source-audit.json) and [raw archive](source-evidence.tar.gz)
retain the new USGS field/channel records and station metadata. The API reports
ADCP procedures, explicit visit IDs, individual measurement times and qualitative
ratings. A visit can contain multiple measurements; explicit visit/time pairs
remain separate, while duplicate ambiguous identities fail the comparison gate.
No nearest-date pairing or averaging manufactures a match.

Field visits help calibrate continuous ratings. Agreement with them is useful
corroboration, not independent withheld truth. The same applies to USGS/CDEC
mirrors of one sensor and paired local-stage/NAVD88 products. Current metadata
does not establish that a historical rating or reference remained unchanged.
The method therefore retains unsupported visit comparisons and unresolved datum
ties as failed gates.

The retrieved BSL page explicitly documents NAVD88 reporting from October 2019.
SB1–SB3 list stage stations and elevation metadata but no explicit vertical datum
or gauge-zero tie. Their pages alone cannot justify combining absolute stages
into one surveyed water surface. A pumping-plant location is not a pumping-flow
measurement.

## Fixed calculations

For every old covered interval, integrate each signed boundary and its absolute
flow. Split piecewise-linear curves at native knots and zero crossings, retain
gaps, and check signed totals against the immutable original ledger before any
sensitivity calculation. The eight upper terms are Wilkins + lower Feather +
Bear + Colusa Drain − Ridge Cut Slough − Big Notch + Butte Slough − Verona.
Colusa mainstem is only a contextual field-measurement comparison, not a new
budget boundary.

The fixed 2%, 5%, 8%, 10% and 15% cases widen the residual by the specified
fraction of summed absolute boundary volume. These are adverse deterministic
error scenarios, not confidence intervals, documented station accuracies or
root-sum-square independent noise. Single-source effects and the fractional
error needed to include zero are diagnostic scales; none is applied as a
correction. Individual measurement-quality percentages and daily-record accuracy
descriptions are different concepts and do not establish 2026 instantaneous
rating errors at these gauges.

Each Wilkins/Verona timestamp is separately shifted by −1 hour, −15 minutes,
zero, +15 minutes and +1 hour. Positive shifts move a source record later. The
old interval mask is used wherever fully supported; an explicitly reported
intersection includes only intervals supported by every shift, with zero shift
recomputed on that same subset. No best shift is chosen. This tests clock
sensitivity, not wave or particle travel time.

## Reproduce

```sh
python tools/validation/river_measurement_audit/fetch.py NEW_FIELD_CACHE
python -m pytest -q python/tests/test_river_measurement_audit.py
python tools/validation/river_measurement_audit/run.py \
  APRIL_DATA PRIOR_BYPASS_CACHE PRIOR_ATTRIBUTION_CACHE \
  PRIOR_ATTRIBUTION_RESULTS_JSON NEW_FIELD_CACHE PRIOR_STAGE_CACHE NEW_OUTPUT
```

The runner verifies old source hashes, source manifests and original volume
arithmetic. It requires NumPy through the existing parsers; the new sensitivity
model itself uses only the Python standard library. Acquisition records failed
providers without substituting values. Analysis refuses to overwrite a prior
output directory. The [completed comparison](RESULTS.md) and
[audited numerical receipt](results_summary.json) retain all five windows,
fixed scenarios and failed field-support gates. No production parameter changed.
