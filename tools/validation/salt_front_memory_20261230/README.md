# How long does an initial salt correction belong to a parcel?

A 25-hour moving average is a proxy for movement of the salt field.
Changes can also arise from storage, mixing or a changing tidal range.
These trials only change an estimate at a station. They do not transfer
water or salt across a face.

Read the columns in report.txt as the continuous phase control followed by
cumulative travel, displacement from the starting concentration and dilution.
Each shows mean station RMSE / MAE in µS/cm followed by counts of losses over
5% relative to control, dates with lower mean RMSE, and wins over holding.
QUAL lines instead show competitor and method RMSE / wins over the competitor.
Negative margin values in groups.json favor the method. The core comparison
omits Port Chicago and Prisoners Point. The earlier group is October 3, October
18 and November 2. The remaining three launch dates form the transfer group.
All dates have been opened previously and hydraulic inputs are retrospective.

Daily and combined windows independently require 80% support. The last day
of November 19 ends at 332 hours. Late starts at hour 120 and covers the rest.
Paired rows average station and hydraulic estimates before scoring. Each
start contributes equally. The unpaired section compares hydraulic methods
to the corresponding hydraulic control. See scores.csv for sign and number
of observations and receipts.json for the fractions of the original level
adjustment retained on days 1 and 5 and at the end, before exponential decay.

## Reproduction

First recreate the [phase outputs](../salt_rank_transfer_20261230/README.md)
in a private scratch directory. Use the same environment and model files.
Set REF to the folder with those verified predictions. Set OUT to an empty
scratch directory outside the source tree. Run from the repository root.

```sh
GM=tools/validation/salt_front_memory_20261230
export PYTHONPATH="$PWD/$GM:$PYTHONPATH"
python -m pytest -q "$GM/test_memory.py"
python "$GM/freeze_memory.py" "$REF" "$OUT"
cmp "$GM/receipts.json" "$OUT/receipts.json"
python "$GM/assess_memory.py" "$OUT" > "$OUT/report.txt"
for f in report.txt groups.json scores.csv qual.csv
do
  cmp "$GM/$f" "$OUT/$f"
done
```

The first process restricts reads to the original training and phase inputs
after checking control digests. It verifies the earlier continuous field and
saves the candidate arrays before a separate process loads measurements.
The latter checks both locks and earlier daily results. All resulting tables
agreed between two runs. No thresholds were selected from these results.
