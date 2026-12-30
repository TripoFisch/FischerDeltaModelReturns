# The pulse that helped one day and overshot the next

The [rolling comparison](../budget216_days_20261230/README.md) showed both the strongest Freeport benefit and the strongest loss in the November 19 panel. The table identifies what the fixed estimate delivered relative to the held flow at each issue. It uses only the same complete 25-hour targets centered during the first day. Each projected contribution was computed before comparing the subsequent measurements.

| Issue at 12:00 UTC | Held RMSE | Fixed RMSE | Observed mean change | From Verona | From American River |
| --- | ---: | ---: | ---: | ---: | ---: |
| November 20 | 80.51 | 21.86 | +80.35 | +58.56 | +0.35 |
| November 21 | 13.40 | 74.81 | +10.48 | +84.24 | +0.60 |

Values are m³/s. The average six-hour Verona reading rose from 436.43 to 471.00, 496.84 and 505.46 over the four blocks ending at the November 21 input cutoff. In four subsequent blocks beginning after issue, the readings averaged 503.45, 496.84, 486.81 and 475.49. The evidence of a later decrease is retrospective. Prior displacement was slowing, but no later upstream reading was available to this experiment at the forecast origin.

Verona accounted for 247,378 of the 249,144 squared-error units lost on November 21. The branch contributions sum exactly to the paired held-error minus fixed-error difference at every start. To attribute this total, multiply the negative of each projected change by the sum of the two forecast errors at each target. This identity shares interaction terms between branches. It cannot isolate the physical cause of the change.

## Wider limits

Of the 18 shifted first-day losses at Freeport, 14 involved movement opposite to the measured mean change. None of the 66 gains did. The large November 21 loss was unusual because the sign was correct. At Vernalis 29 of 33 losses had the wrong sign. On October 4 at 08:00 UTC, the worst individual loss there, the measured change was +2.83 m³/s while the estimate was −0.73. The largest negative contribution came from Modesto, at −0.82 m³/s.

The diagnosis points to crest timing and amplitude on the Sacramento and to an independent direction problem at Vernalis. No score, station, holdout or water delivery is changed.

## Reproduction

Use the [preceding setup](../budget216_calibration_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BU=$V/budget216_pulse_20261230
export PYTHONPATH="$PWD/$BU:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BU/check_pulse.py"
python -B "$BU/pulse_attribution.py" "$REF" "$OUT/pulse.json"
cmp "$BU/results.json" "$OUT/pulse.json"
~~~
