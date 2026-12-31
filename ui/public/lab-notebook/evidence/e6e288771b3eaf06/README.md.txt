# One estimate per station, one forecast start

The [initial issue](../delta_tide_outlook_20261231/README.md), [slow corrections](../delta_drift_forward_20261231/README.md), [flood test](../delta_flow_forward_20261231/README.md) and [two river pairs](../delta_river_forward_20261231/README.md) have the same launch and timing. The selection digest in network.json fixes every registered value, including the four comparisons at every target. The primary selection from those files was recorded at 11:48:28 UTC on December 31, before the first eligible measurement.

The result is one network forecast. Forty values at Mossdale differ from the previous network estimate. Every other value is unchanged. That small difference is important when interpreting any future gain.

## Verification

Use the [transfer study](../delta_river_forward_20261231/README.md) path configuration with that folder and this one also on PYTHONPATH. Use the four private forecasts in registration order and a settled observation archive. After the window ends, run the following.

```sh
python -m pytest -q test_network.py
python network.py ../delta-tide-outlook/predictions.json ../delta-drift-forward/predictions.json ../delta-flow-forward/predictions.json ../delta-river-forward/predictions.json fdmr.sqlite result.json --through 2027-01-14T12:00:00Z
```

Only complete half-day cutoffs are accepted. All four forecast validations and the new selection digest must match before any observations are loaded. Count a win when the station RMS error is smaller on identical observations. A positive margin means the new estimate reduced error. AbsoluteGain compares pooled mean absolute errors. MedianGain compares medians of station RMS error. When a comparison error is zero the percent is undefined. The exact window includes only exact measurement times from days 2–14. The elapsed window includes part of day one. A missing window cannot qualify.
