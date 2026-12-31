# Storm forecast selection across a linked river

Use the [river storm archive](../river_storm_traces_20261231/README.md) directory layout and environment with its study directory and this one added to PYTHONPATH. Supply the previous raw archives and forecasts in `$storm/raw` and `$storm/sealed`. The second command is independent of observations. Do not request replacement weather files or substitute a later issue.

```sh
q=tools/validation/river_storm_shape_20261231
python -m pytest -q "$q/test_shapes.py"
python "$q/shapes.py" "$storm" "$next"
python "$q/assess.py" "$next" "$database" "$storm/sealed/stations.csv"
```

The [regional gauge list](../../../regions/sf-bay-delta/region.toml) identifies the Upper Sacramento main channel at Bend Bridge, Colusa and Wilkins Slough. For Cache Creek the gauge pair is Rumsey and Yolo. For each lead block, take each member's average change since the final hour of the deterministic hydrograph. Compare the mean, median and upper tenth across members at that point. Require positive mean change at a second gauge. The number of hours with this support is recorded in coverage.csv. Two positive forecasts could reflect one storm upstream or separate inputs, so the rule does not infer a propagation speed.

The other approaches do not need a geographic match. The trimmed estimator removes the lowest and highest tenth by rank at every lead, rounding the removed counts down. The shape estimator keeps the closest half of whole traces rounded up, including ties. It considers only the preceding 48 hours of forecasts already issued at the start.

In summary.csv the root mean square column is the median of per-station errors. The absolute error column weights by number of hourly pairs. The seasonal full14 and beyond rows include unchanged sites. The agency rows compare only hours actually published by the agency. The extra checks on the receipt cohort show breadth and station losses as well as the two required aggregate metrics.
