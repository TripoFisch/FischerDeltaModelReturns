# Does a shorter memory protect the station forecast?

This study uses the historical station series only. The direct and half
controls must reproduce the earlier timing experiment exactly. Short uses
the same change with an exponential time constant of 24.841202 hours.
Gentle takes half of that. Prior projects three earlier lunar days
onto the shift. Overlap accepts only the common signed change across
two disjoint sets of three cycles. None uses hydraulic forecasts.

In compare.txt the first number is the unmodified station mean followed
by direct, half, short, gentle, prior and overlap. Each entry gives RMSE
and MAE in µS/cm followed by counts of losses above 5% and wins over holding.
The four competitor lines instead give mean RMSE and wins against QUAL.
QUAL and holding precede the methods on those lines. Daily errors and
counts are in groups.json. The moved starts verify a single week.

Use the [station clock environment](../salt_lunar_transfer_20261230/README.md).
The previous frozen station controls must be in a sibling directory named
lunar. Use a fresh empty OUT with that same parent. Freeze twice in separate
directories before scoring.

```sh
GY=tools/validation/salt_lunar_duration_20261230
export PYTHONPATH="$PWD/$GY:$PYTHONPATH"
python -m pytest -q "$GY" "$GX" "$GW" "$GV" "$GS" "$GT" "$GM" "$SD"
python "$GY/lunar_duration.py" freeze "$OUT"
cmp "$GY/receipts.json" "$OUT/receipts.json"
python "$GY/lunar_duration.py" assess "$OUT" > "$OUT/report.txt"
python "$GY/lunar_duration.py" compare "$OUT" > "$OUT/compare.txt"
for f in compare.txt comparison.json matched.csv groups.json stations.csv report.txt
do
  cmp "$GY/$f" "$OUT/$f"
done
```
