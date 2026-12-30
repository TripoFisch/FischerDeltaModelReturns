# What survives the reporting delay?

Follow the [timing test](../salt_pulse_clock_20261230/README.md)
and [delivery trial](../salt_phase_delivery_20261230/README.md).
BASE must contain those frozen pulse and stress directories. Use a new
empty OUT. From the repository root in the same environment run

```sh
GS=tools/validation/salt_pulse_latency_20261230
export PYTHONPATH="$PWD/$GS:$PWD/$GT:$PWD/$GM:$PWD/$SD:$PYTHONPATH"
python -m pytest -q "$GS" "$GT" "$GM" "$SD"
python "$GS/latency_clock.py" "$BASE" "$OUT"
cmp "$GS/receipts.json" "$OUT/receipts.json"
python "$GS/latency_score.py" "$OUT" > "$OUT/report.txt"
for f in report.txt groups.json dense.csv qual.csv
do
  cmp "$GS/$f" "$OUT/$f"
done
```

Run the prediction twice before verification. The first script enforces
the issue times, masked histories, station input locks and the full set
of nominal pulse forecasts. The second matches sample counts and errors
with the earlier delivery results. The observations are the same in all
four scenarios. Absolute scores across scenarios may use different stations.
Use shared groups for same-site comparisons.

The columns in report.txt give the continuous control, wave timing,
rising and falling limb timing, median crossings, agreement, midpoint
and confidence-weighted agreement. Each shows RMSE / MAE in µS/cm followed
by losses over 5%, dates with both errors lower and prior wins over holding
that were lost. The QUAL groups use the same convention for lost wins over
DSM2. Group qual1 excludes the two uncertain positions. The point estimates
are conditional on reconstructed hydraulics. No observation vintage or
future forcing is certified by the masks.
