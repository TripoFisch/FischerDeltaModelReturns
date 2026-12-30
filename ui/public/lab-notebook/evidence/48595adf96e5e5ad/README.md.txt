# Earlier half-week checks

The independent waveform screen sees quarters 9–90 of the opening
hydraulic day and prior measurements aligned to cycles four, five and
six. Both the control and candidate use the existing continuous
correction and the 120-hour taper. Compare the unrounded series before
the final floor, on paired valid quarters. Remove the mean of each paired
series before checking squared differences or projecting residuals.
A cycle with fewer than 62 paired quarters has no vote and contributes
zero projection. The directional test requires at least one nonzero
direction in each half-week and no conflict among the four estimates.
The historical week shares a common tide and forcing. These are disjoint
samples, not different seasons.

Use the earlier locked timing controls and report as a baseline. Leave
the observation and competitor masks unchanged, with the same precision
for wins and losses. Report changes in both root mean square and mean
absolute error on the dates, as well as the change in nominal first-day
failures. A win lost on either main horizon disqualifies a candidate.
No thresholds or timing choices are specific to a station.

## Reproduction

Start with [the delivery-clock setup](../salt_pulse_latency_20261230/README.md).
Set SRC to its frozen output directory for the four scenarios, with 24 arrays.
Use a fresh empty OUT for each repeat. From the repository root run

```sh
GV=tools/validation/salt_pulse_veto_20261230
export PYTHONPATH="$PWD/$GV:$PYTHONPATH"
python -m pytest -q "$GV" "$GS" "$GT" "$GM" "$SD"
python "$GV/freeze_veto.py" "$SRC" "$OUT"
cmp "$GV/receipts.json" "$OUT/receipts.json"
python "$GV/grade_veto.py" "$OUT" > "$OUT/report.txt"
for f in report.txt groups.json dense.csv qual.csv
do
  cmp "$GV/$f" "$OUT/$f"
done
```

The forecast process reproduces the unshifted continuous forecast and the
existing midpoint exactly. The verifier checks the earlier clock scores
and sample counts for every comparison. The report lists the continuous
control, midpoint, direction, votes and projection. Each value gives RMSE
and MAE in µS/cm with three counts in parentheses. They are the number of
station starts over 5 percent worse, dates improving on both measures and
prior wins lost to holding, all relative to the continuous control. The
mid_losses and mid_large fields compare with the midpoint. Negative
margins favor the estimate against holding or QUAL, as applicable.
