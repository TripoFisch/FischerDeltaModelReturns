# Could the upstream gauges have helped at the first Vernalis report?

At the critical measurement on November 25 at 20:45 UTC, [the local record](../budget216_receipt_20261230/README.md) had no usable prior reference under the surviving-write scenario. This test used no local history at all. It asked whether readings at Crows Landing, Ripon and Modesto could have reached Vernalis and become available by the time of that report.

| Scenario | Effective report UTC | Incoming keys at 0.5, 1 and 2 m/s | Available arrival range |
| --- | --- | --- | --- |
| Surviving final writes | 21:04:19 | 0, 0, 0 of 3 | Unknown |
| Uniform 15-minute delay | 21:00:00 | 3, 3, 3 of 3 | 22.94–23.33 m³/s |

Only the artificial regular clock supports this comparison at the critical receipt. The observed high number exceeded all three warning thresholds against those upstream estimates. The surviving archive gives no contemporaneous support and cannot establish what earlier releases actually knew. No older row was backdated or imputed.

## Wider controls

Among 2,720 surviving advances at 14 receiving gauges, 2,609 had all upstream supports, 56 were partial and 55 had none. No numerical warning arose. The two-times rule caught 2,607 of 2,609 large controlled tenfold disturbances where it could be evaluated. Under regular delay there were 130,183 complete supports out of 131,297 decisions. The same rule indicated four natural discrepancies and 129,489 of 130,130 controlled positive changes with all inputs and at least 5 m³/s displacement. The stricter two alternatives lost detection at MST.

A successful controlled test cannot prove sensor failure, and the absence of evidence at the real event fails this study's central requirement. Keep the missing-history warning. A future operating record would need first-seen versions and the full admission history of all feeding branches. Neither these indicative sums nor the artificial clock should replace a missing forecast.

## Reproduction

Use the [preceding setup](../budget216_days_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BH=$V/budget216_cold_20261230
export PYTHONPATH="$PWD/$BH:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BH/check_cold.py"
python -B "$BH/upstream_cold.py" "$REF" "$OUT/cold.json"
cmp "$BH/results.json" "$OUT/cold.json"
~~~
