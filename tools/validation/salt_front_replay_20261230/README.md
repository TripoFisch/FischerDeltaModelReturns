# Salt fronts in the six hydraulic replays

Use the [delivery experiment setup](../salt_delivery_20261230/README.md)
and the existing tide-memory form directory with the six authorized
training histories and independent baseline field files. Keep F outside
the repository. Forecast and grading processes run separately.

```sh
SF=tools/validation/salt_front_replay_20261230
export PYTHONPATH="$PWD/$SF:$PYTHONPATH"
python -m pytest -q "$SF/test_front.py"
python "$SF/front.py" "$F"
cmp "$SF/receipts.json" "$F/receipts.json"
python "$SF/grade_front.py" "$F" > "$F/report.txt"
for f in dense.csv qual.csv groups.json report.txt; do cmp "$SF/$f" "$F/$f"; done
```

For each group in report.txt the columns give the original hydraulic
trajectory, the standard fading offset, concentration weighting, gradient
weighting and rank adjustment. Each entry gives mean RMSE/MAE in µS/cm,
then a count of errors more than 5 percent worse than the standard offset.
Pair rows average each prediction with the unchanged lag and echo station
estimate **before** scoring. QUAL rows begin with the competitor, holding
and station alone, followed by the same five hydraulic options and then
the five combinations. The number after the slash on those rows counts
wins. The subset omits two less certain station locations.

Each 25-hour block retains the baseline average correction before the
common exponential taper and clipping. The rank method adjusts the tidal
spread with the same ordering as the modeled tide. The partial final block
uses its own ranks. This operation describes local conductivity and has
no claim to conserve salt mass in a network. A 25-hour pattern need not
repeat on a new tide. Hydraulic forcing can use data known only after
issue, so even an improvement here needs an independent forecast test.
November 19 ends after 332 hours and has particularly sparse coverage.
