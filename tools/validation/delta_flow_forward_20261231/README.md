# Prospective test on the Sacramento and Georgiana Slough

This four-station supplement is tied to the same December 31 launch as [the original forecast](../delta_tide_outlook_20261231/README.md) and [the earlier drift supplement](../delta_drift_forward_20261231/README.md). It adds no new launch or observational data. It was closed at 11:33:06 UTC, before the noon verification boundary. None of the earlier files changed.

The issued discharge went outside the earlier range, so the guard retained the earlier trajectory. Both unguarded alternatives are frozen too. They change 71 of 89 targets at each gauge. A future check can therefore test whether the guard prevented a loss or missed a gain. The guarded series cannot receive credit for a new win when it made no change.

## Grading after the last target

Use the model environment with PYTHONPATH including the repository's python, tools/validation, and these validation directories suffixed with _20261231. Include delta_flow_forward, delta_flow_event, delta_flow_regime, delta_flow_memory, delta_drift_forward, delta_drift_context, delta_drift, delta_tide_outlook, delta_tide_age, delta_tide_trust, delta_dispersion, delta_halfday, salt_slow, salt_vintage, salt_provenance, river_memory, river_offset, river_response, river_guidance and river_seasons.

With this study directory on the search path, the three prediction files retained privately in their registration order, and a settled copy of the measurement archive, run the following only once the window is mature.

```sh
python -m pytest -q test_flood.py
python score_flood.py ../delta-tide-outlook/predictions.json ../delta-drift-forward/predictions.json ../delta-flow-forward/predictions.json fdmr.sqlite new-report.json --through 2027-01-14T12:00:00Z
```

The scorer verifies all three original files, control series, registration times and methods. It refuses an early cutoff and records measurement coverage before grading. The first day was already underway at registration and is excluded from the main comparison. Missing days remain a failure of support. No rerun of the registration step is needed.