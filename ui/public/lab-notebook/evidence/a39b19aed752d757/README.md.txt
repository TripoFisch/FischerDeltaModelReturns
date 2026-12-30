# Station-only transfer of the timing rule

These forecasts use historical station readings and the previous locked
station model alone. This is a test of transferring the clock method
to a different forecast. The seven older dates have no paired hydraulic
predictions for this experiment. They cannot establish hydraulic skill.

Read compare.txt in order of previous mean, direct change, gradual change,
constant half change and change shared by both component predictions.
The early group is April and September in 2017 and 2018. Calendar contains
April 2022 and April and September 2023. Recent covers six open 2026 windows.
Each cell gives RMSE / MAE in µS/cm and counts of losses exceeding 5%
and wins over holding. At the bottom, the competitor rows begin with QUAL
and holding, followed by the same methods with RMSE and wins over QUAL.
The 15 core matches exclude two uncertain station positions.
The weekly cut starts seven days earlier and verifies a single week.
A dense record has 80% coverage or better. All group estimates give
equal weight to station starts. See groups.json for individual days.

Follow the [station setup](../salt_station_phase_20261230/README.md)
and the [clock setup](../salt_clock_transition_20261230/README.md).
Use an empty OUT. Freeze twice before scoring, from the repository root.

```sh
GX=tools/validation/salt_lunar_transfer_20261230
export PYTHONPATH="$PWD/$GX:$PYTHONPATH"
python -m pytest -q "$GX" "$GW" "$GV" "$GS" "$GT" "$GM" "$SD"
python "$GX/lunar_transfer.py" freeze "$OUT"
cmp "$GX/receipts.json" "$OUT/receipts.json"
python "$GX/lunar_transfer.py" assess "$OUT" > "$OUT/report.txt"
python "$GX/lunar_transfer.py" compare "$OUT" > "$OUT/compare.txt"
for f in compare.txt comparison.json matched.csv groups.json stations.csv report.txt
do
  cmp "$GX/$f" "$OUT/$f"
done
```

The station predictor uses the earlier guarded input list. Reproduction
runs agreed on every forecast lock and result file. Scoring reproduced
all 3,354 prior station, date and horizon controls.
