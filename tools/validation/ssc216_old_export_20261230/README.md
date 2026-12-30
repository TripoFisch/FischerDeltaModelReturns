# Are the optical peaks measuring this much material?

Read the [protocol](protocol.md) before interpreting the estimates. At Old River the converted optical peaks lie above all modeled cell concentrations. The calibration has little direct support at the highest readings. Of 229 high quarters, 56 had at least three earlier bottle days within a multiplicative factor of 1.25 and the observed historical range. This is a test of support, not a validation at those hours.

The reading tables show original regional estimates, stressed estimates using earlier observed-to-predicted ratios, and sensitivity to the five nearest earlier optical readings in logarithmic space. Counts above all cells for the latter are conditional on the reported support. No observations have been clipped. Holding or extrapolating from a different site is not used.

Load estimates assume an optical point is representative of the water crossing the section. Each quarter multiplies concentration by discharge and 900 seconds. The factor 0.9 converts mg/L and cubic metres per second to kg over that interval. Negative-direction amounts are reported as positive magnitudes before taking the signed difference. Gross changes can count the same water many times. Missing discharges are not filled for the measured comparison. The additional mass in the reach is a separate calculation based on instantaneous volume. It is not an estimate of required new input across a tidal cycle.

## Offline reproduction

Use the [earlier archive setup](../ssc216_old_river_20261230/README.md), the checked [source intervention](../ssc216_old_supply_20261230/README.md) in SOURCES and the [station run](../ssc216_monitor_point_20261230/README.md) in POINT_RUN. W must contain the original trusted hydraulic cases.

~~~sh
LOAD=$V/ssc216_old_export_20261230
export PYTHONPATH="$LOAD:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$LOAD"/check_*.py
python -B "$LOAD/inventory.py" "$OBS" "$W" "$SOURCES" "$POINT_RUN" "$OUT/conditional.json"
cmp "$LOAD/results.json" "$OUT/conditional.json"
~~~

The registered 90-day cutoff applies before looking at any magnitude. The older samples do not certify the installation, uncertainty or response of the instruments during the scored weeks.
