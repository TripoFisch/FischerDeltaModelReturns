# Timing a simulated salt pulse

For every launch we used only the prior three measured cycles and the first
modeled wave to select the shift. The reference day is twice the 12.420601
hours used in the [travel work](../bay_depth_travel_20261229/admittance.py).
The core uses forecast quarter numbers 9 through 90, numbered from one.
The largest positive correlation must be unique, exceed no-shift correlation
and favor the same direction on all three passes. Increment scores compare
adjacent valid quarters only. The crossing score correlates signs about the
median. It often ties and then leaves the salt field alone.

In receipts.json each shift is signed in quarter hours. A negative shift
samples the model at an earlier quarter to delay the modeled pulse. The
offset in the current mean is unchanged, but moving the anomaly near the
boundaries and clipping negative values can change the integrated estimate.
This procedure adjusts a point estimate without altering the hydraulic or
salt budget of any channel.

Read report.txt in order of the continuous control, wave, limb and crossing.
Each entry shows RMSE / MAE in µS/cm, then counts of losses over 5%, improved
date averages, and wins over holding. The QUAL rows show RMSE and wins over
the competitor. See the [memory guide](../salt_front_memory_20261230/README.md)
for windows, coverage, historical limitations and how to set REF, GM and OUT.
Use a fresh empty OUT and the existing private phase predictions.

```sh
GT=tools/validation/salt_pulse_clock_20261230
export PYTHONPATH="$PWD/$GT:$PWD/$GM:$PYTHONPATH"
python -m pytest -q "$GT" "$GM"
python "$GT/pulse_clock.py" "$REF" "$OUT"
cmp "$GT/receipts.json" "$OUT/receipts.json"
python "$GT/verify_pulse.py" "$OUT" > "$OUT/report.txt"
for f in report.txt groups.json scores.csv qual.csv
do
  cmp "$GT/$f" "$OUT/$f"
done
```

The earlier freeze_memory.py and assess_memory.py implement the common
forecast isolation and scoring. Two separately frozen runs agreed before
scoring and all output tables matched. These are conditional replays.
Availability of the last few measurements at launch remains a separate test.
