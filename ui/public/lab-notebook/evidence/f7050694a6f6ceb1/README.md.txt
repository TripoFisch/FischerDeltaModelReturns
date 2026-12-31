# Persistence of background salt movement

A random-walk bound can be too restrictive if the model foresees the same change for days. This experiment relaxes that bound for a persistent trajectory, a movement shared by the channel network, or both. The measured readings for these dates were examined before this study. These exploratory wins cannot be used as if we had issued the revised forecasts.

## Files and methods

Use the [prior estimates](../delta_tide_trust_20261231/README.md) and the [stationary exchange graph](../delta_dispersion_20261231/plan.md). Use the same PYTHONPATH and also include this directory, delta_dispersion_20261231 and delta_tide_age_20261231. Use a fresh folder with the 31 December 00 UTC scoring snapshot, the published 04:45 Delta geometry and the prior forecast.jsonl.

```
python -m pytest -q test_motion_delta.py
python lock_drift.py PREVIOUS/forecast.jsonl STORE/ledger/sf-bay-delta.sqlite GEOMETRY/delta.json NEW
python score_drift.py STORE NEW
```

* The first program consults the issued forecasts, locations, channel geometry and previous method weights. The second opens the verifying observations, requires the frozen trajectory hash and reproduces the original forecast errors.
* **path** gradually frees the previous envelope. **restore** applies that adjustment to the combined estimate from the prior study. **coherent** uses the signs of connected forecasts in place of temporal persistence. **joint** requires evidence of both persistence and agreement. Both spatial rules retain the earlier combined forecast wherever fewer than two donors are available. They do not estimate new marsh salinities.
* In coverage.json, pathEnd compares net motion with the total movement of the smoothed forecast. agreeEnd is the aligned fraction of the weighted donor vote after opposing votes cancel. motionEnd is the change in the smoothed issued series, in its own units. These diagnostics use model values only. The seal identifies the original line-delimited audit records.
* The summaries use median station RMSE and mean absolute error weighted by matched readings. Full views preserve published values where the history is insufficient. Eligible views include a held-reading control. The older subset requires a verified prior reading over six hours old. GSS, SDC, MDM and VCU identify Georgiana Slough, Sacramento River above the Delta Cross Channel, Middle River and Victoria Canal. See checks.csv for failed decisions and stations.csv for local errors in each quantity's original units.
