# Introducing a clock change without a jump

The starting point is the earlier combined wave and rate change before
the nonnegative floor. The taper introduces the shift over two M2 cycles.
The station check projects the centered difference between the original
local and corrected hydraulic estimates onto that proposed change.
The multiplier lies between zero and one. A missing or flat comparison
leaves the estimate unchanged. The fixed version holds the opening value
and the moving version rechecks in centered 25-hour forecast windows.
Both inputs are already formed estimates and have common historical inputs.

Run from the [earlier veto environment](../salt_pulse_veto_20261230/README.md)
with SRC pointing to the 24 locked latency arrays and a fresh empty OUT.

```sh
GW=tools/validation/salt_clock_transition_20261230
export PYTHONPATH="$PWD/$GW:$PYTHONPATH"
python -m pytest -q "$GW" "$GV" "$GS" "$GT" "$GM" "$SD"
python "$GW/clock_transition.py" "$SRC" "$OUT"
cmp "$GW/receipts.json" "$OUT/receipts.json"
python "$GW/grade_transition.py" "$OUT" > "$OUT/report.txt"
for f in report.txt groups.json dense.csv qual.csv
do
  cmp "$GW/$f" "$OUT/$f"
done
```

The summary uses the same columns as the earlier veto study. The six
predictions are the continuous control, original midpoint, gradual shift,
opening station agreement, moving agreement and constant half change.
The last six lines count the nominal stations with measurements at launch
and give the mean and maximum absolute step to the first paired prediction
in µS/cm. Normal water motion can cause a real change over 15 minutes.
