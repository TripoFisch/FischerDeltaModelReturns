# Running the Delta cutoff check

The test uses generated values at 11:30 and 11:50 UTC on 1 January 2020, then optionally adds one at noon or ten minutes after noon. The model issue is noon. The worker starts at 12:12. No private observations, service credentials, live feeds or archived periods are needed. Use the project Python environment from the repository root.

```sh
case_dir=tools/validation/delta_issue_cutoff_20261230
python "$case_dir/compare.py" | cmp - "$case_dir/results.json"
python -m pytest -q python/tests/test_delta_issue_cutoff.py
```

The arrays in results.json give air temperature in degrees Celsius, inlet water temperature in degrees Celsius and suspended sediment concentration in mg/L, in that order. Air pressure, cloud cover, wind and dew point also enter the byte comparison. The control passes the worker clock into the real observation readers, as the previous worker did. The candidate passes the published quarter hour. Both write the same stated issue. The byte check compares the full weather and inflow sidecar within each clock case.

The five worker checks use a temporary SQLite store. They exercise the real command parser, observation readers, gate classification, inflow preparation, assumption timestamps and quality file writer. External solvers and final publication are replaced with test doubles. A strong gate flow at 11:50 needs one more observation to confirm opening. A second reading at noon must count, one second or ten minutes later must not. The retrospective publication check uses the conductivity inlet because the worker only writes its separate transport-quality input file during live runs.

Before the live repair the measured-weather support and quality bytes differed. Before aligning published replay inputs the 12:12 replay gave conductivity 11 instead of 10 at record 2800 of the generated inflow vector. The correction keeps the offline 12:12 replay at 11. All five worker checks passed after the change, as did all 43 companion checks in test_delta_quality_paths.py, test_operated_quality.py, test_tidal_mean_hold.py, test_dsm2_forecast_coverage.py and test_depletion.py in python/tests. The checked input comparison matched results.json byte for byte.
