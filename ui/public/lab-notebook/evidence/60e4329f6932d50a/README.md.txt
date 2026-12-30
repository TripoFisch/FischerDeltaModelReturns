# How much does a delay in receiving measurements matter?

We changed the observations available to **both** the hydraulic correction
and the local tidal estimate. The hydraulic trajectory remains a conditional
reconstruction. These tests cannot recreate the vintage of each public
measurement or prove what weather and discharge information was available.

The first-day gain is vulnerable to missing hours. The continuous estimate
still improved the five-day and full-window mean RMSE and absolute error
under each test. Six hours without measurements left only 165 eligible
shape updates among 214 station predictions. We could assess 211 of those
predictions against dense measurements for the full period. The six-hour
gain there was just 0.10 µS/cm. At the 21 shared comparator sites and starts
it slightly worsened the error. Day 14 alone also deteriorated slightly.

## Reading the evidence

The report orders paired estimates as uniform, fixed-block timing,
continuous timing, minimum agreement and coverage discount. Entries show
RMSE/MAE in µS/cm. The numbers in parentheses count losses over 5 percent
and dates with lower means for both errors. Each comparison uses that
scenario's own uniform correction. Shared rows restrict support to the
same stations and dates across all four conditions. Every dense score
requires at least 80% coverage. November 19 has 80 slots in its last day.
QUAL and core lines report RMSE and number of wins against DSM2. Core
omits the two less certain station positions.

The files include the individual events and both hydraulic and combined
summaries. In groups.json the omission limits are the smallest and largest
average changes after removing one site or one date. In receipts.json
variation measures the mean quarter-hour step. Seams restricts that
calculation to the boundaries between 100-quarter blocks. Neither metric
establishes physical realism.

## Reproduce

Use the [prior transfer setup](../salt_rank_transfer_20261230/README.md),
the [station replays](../salt_delivery_20261230/README.md) and original
six input fields. Set L to the private scratch root. The remaining steps
can run offline. Keep these validation directories first in the Python
path because the earlier study includes another module named front.

```sh
SD=tools/validation/salt_phase_delivery_20261230
export PYTHONPATH="$PWD/$SD:$PYTHONPATH"
mkdir -p "$L/salt"/{phase,delivery,stress}
python "$SR/prepare_transfer.py" phase "$L/salt/phase"
for m in now hour six spike; do python "$SALT/deliver.py" "$L/salt/delivery" "$m"; done
python "$SD/freeze_delivery.py" "$L/salt" "$L/salt/stress"
cmp "$SD/receipts.json" "$L/salt/stress/receipts.json"
python "$SD/grade_delivery.py" "$L/salt/stress" > "$L/salt/stress/report.txt"
for f in report.txt groups.json dense.csv qual.csv; do cmp "$SD/$f" "$L/salt/stress/$f"; done
python -m pytest -q "$SD/test_delivery_phase.py" "$SG/test_phase_trust.py" "$SR/test_transfer.py" "$SF/test_front.py" "$SALT/test_delivery.py"
```

The two runs produced identical forecast hashes and all four output
files. The original timing curves matched exactly. All 24 controls passed.
