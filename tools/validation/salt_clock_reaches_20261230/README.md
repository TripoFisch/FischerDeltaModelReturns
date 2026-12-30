# Following conductivity peaks between gauges

Start from the [clock comparison](../salt_clock_transition_20261230/README.md).
Use the same environment with SciPy and NumPy, the earlier private extracts
and verified nominal predictions. Set EXTRACT to the geometry archive,
SRC to the transition forecast directory and OUT to fresh scratch space.

```sh
GZ=tools/validation/salt_clock_reaches_20261230
export PYTHONPATH="$PWD/$GZ:$PYTHONPATH"
python "$GZ/clock_routes.py" "$EXTRACT" > "$OUT/routes.json"
cmp "$GZ/routes.json" "$OUT/routes.json"
python -m pytest -q "$GZ"
python "$GZ/clock_assess.py" "$SRC" "$OUT" > "$OUT/report.txt"
for f in report.txt summary.json site.csv reach.csv observed.csv
do
  cmp "$GZ/$f" "$OUT/$f"
done
```

See screens.md for frozen filters, sign conventions and time windows.
In report.txt each row gives period, group, station or ordered pair,
stable and eligible counts, then mean absolute timing errors in minutes
for raw, continuous control, full timing shift, moving agreement and
gradual transition. Bias is median signed error of the continuous control.
The last two numbers count the correct direction and all nonzero proposed
directions against a nonzero control error. Earlier includes October 3,
October 18 and November 2. Transfer includes the remaining starts.

The station table compares each hydraulic signal with the local measurement.
The reach table compares changes in timing along a waterway. Its error
column is modeled lag minus observed lag, wrapped. The observed table also
includes the three prior lunar days. Weak or unstable values are retained
for audit but excluded from the common stable comparisons. All times are
minutes, amplitudes and residuals are in µS/cm. Neighboring routes can share
segments or gauges. Counts should never be read as independent trials.
