# Meter delivery and a moving salt front

The instant-reading update from the [launch test](../salt_launch_memory_20261230/plan.json)
looked promising on average. Withholding one hour of *all* input readings
before fitting either component reversed that gain in both later calendars.
An isolated 30 percent upward error was especially damaging. Neither a
median mismatch nor moving the predicted wave by up to an hour solved both
problems. An error injected into one reading also changes the forecast
used as the baseline. Compare alternatives within each scenario.

[Day-one scores](report.txt) give station-start counts and columns for
holding, equal average, offset, median and phase, in that order. Each entry
reports RMSE/MAE in µS/cm with the count of RMSE increases above 5 percent
in parentheses. In the final four lines each pair gives error and number
of wins against QUAL. The [coverage file](support.json) counts estimates
before observation screening. Six-hour withholding admits 21, loses two,
and does not simply select a subset. The aligned rows in [groups](groups.json)
compare the delayed baseline with the original over common station starts.
The other group results use every eligible start with at least 80 percent
of target readings, including the truncated last day on November 19.

[Matched replay scores](qual.csv) use the archived QUAL RMSE for the same
pinned targets from [the earlier checks](../bay_tide_window_20261229/README.md).
We verified observation counts, replay errors and the earlier midpoint.
The three shared starts have seven sites at five days and at the full
14 days. The five-site sensitivity omits Port Chicago and Prisoners Point.
Raw means the earlier hydraulic replay. Hydraulic means its corrected
trajectory. Pair columns average concentrations at each quarter hour
before scoring. These replays can use later hydraulic forcing. They are
not a test of forecasts as actually issued. No comparator value was used
to generate an estimate.

## Reproduction

Use the archived training and proof files, the original window archive
and environment from [the tide-window study](../bay_tide_window_20261229/reproduce.md).
Set TM to the private tide-memory directory, ST to the private tide-window
directory and F to an empty scratch directory. The commands run from the
repository root. Use the validation script paths from the checkout.

```sh
export PRIOR_MEM="$TM" TW_CACHE="$ST" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
SALT=tools/validation/salt_delivery_20261230
export VAL="$PWD/tools/validation"
export PYTHONPATH="$PWD/$SALT:$VAL/salt_launch_memory_20261230:$VAL/salt_wave_shape_20261230:$VAL/bay_tide_window_20261229:$C40:$C39:$C38:$C37:$C36:$C35:$PRIOR:$VAL:$PYTHONPATH"
python -m pytest -q "$SALT/test_delivery.py"
for condition in now hour six spike; do
  python "$SALT/deliver.py" "$F" "$condition"
  cmp "$F/$condition.json" "$SALT/$condition.json"
done
python "$SALT/verify_delivery.py" "$F" > "$F/report.txt"
for f in dense.csv support.json groups.json qual.csv report.txt; do
  cmp "$SALT/$f" "$F/$f"
done
```

All four sets of predictions and five scored files repeated identically.
Five synthetic tests include poisoning every withheld value and checking
that every prediction and history receipt stays unchanged. These stress
tests do not estimate actual reporting delays or the probability of a
hardware failure. Archived histories still may contain corrections made
after the fact.
