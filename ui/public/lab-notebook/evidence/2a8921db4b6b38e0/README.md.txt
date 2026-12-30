# Read-only assessment of the original arrival results

The [original dated registration](../../../docs/lab-notebook/entries/budget216-arrival-20261230.json) and [protocol](../budget216_arrival_20261230/protocol.md) precede the calculations. That registration remains open in its original form. Its [completed results](../budget216_arrival_20261230/results.json) were already known at the time of this separate assessment. The decision is recorded here. The source and output hashes in review.json identify the exact unchanged inputs.

## Does an upstream measurement help before a new forecast arrives?

The same one-hour reporting lag, three-hour maximum missing-data hold in history and 336-hour target series were used for every forecast. These are retrospective controls because the saved readings were ingested later. They measure what the observed timing pattern can explain. Claims about what any provider issued would require a preserved issue archive.

The trial covers 105 station and start combinations and 35,181 of 35,280 station-hours. The broader San Joaquin route reuses the Vernalis outlet. It is shown separately along with signed Freeport. This prevents counting the same outlet twice in the group comparison. At each outlet the measured errors are pooled before division by the observed RMS. The group score weights these normalized errors equally across sites. Positive gain means the trial makes a smaller error than a held receiving gauge.

| Method | Four deficits, first day | Four deficits, full | Other nine, first day | Other nine, full |
| --- | ---: | ---: | ---: | ---: |
| Delay only | −265.69% | −74.69% | −128.79% | −4.08% |
| Add previous net exchange | −52.69% | 3.21% | −19.24% | 14.89% |
| Apply the previous ratio | −40.59% | 1.35% | −30.09% | 18.38% |
| Apply the change arriving since cutoff | 10.20% | −1.23% | −11.39% | 17.12% |

At Ripon, anchoring the change improved first-day RMSE from 1.508 to 0.796 m³/s. The full-period improvement from adding previous net exchange was 7.047 to 4.889 m³/s, with only three of seven starts better. At Colusa the same exchange raised RMSE from 25.542 to 42.677 m³/s. At Modesto the ratio method helped over two weeks but raised first-day RMSE from 2.480 to 6.469 m³/s. At Vernalis the change method lowered first-day RMSE from 4.541 to 1.792 m³/s on the short upstream route. No rule met the broad conditions.

The delivery ledger uses sampled point rates on fixed one-hour intervals. input plus gain minus loss minus storage_change equals delivered in million cubic metres. The signed adjustment includes any correction needed to keep a one-way flow nonnegative. This identifies the additional water a forecast would require. It cannot prove that a groundwater exchange, intake or return actually supplied it. The control called hold can itself require a substantial change to the water budget. Site methods, signed bias, absolute errors, daily RMSE and start counts are in the original results.json. The greatest numerical closure discrepancy was below 5 × 10⁻¹⁶ relative.

## Reproduction of the original trial

Use the [source](../budget216_sources_20261230/README.md) and [balance](../budget216_balances_20261230/README.md) setup. The forecast functions receive only an already truncated history plus a prescribed constant incoming continuation. Changing all data after cutoff cannot change a forecast. The output directory must be fresh.

~~~sh
G=$V/budget216_arrival_20261230
export PYTHONPATH="$PWD/$G:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$G/check_controls.py"
python -B "$G/controls.py" "$REF" "$OUT/controls.json"
cmp "$G/results.json" "$OUT/controls.json"
~~~

## Independent check without gauge access

The decision check reads the earlier registration and evidence as immutable input. It reconstructs all 24-hour and 14-day scores from per-start summaries. The largest relative discrepancy in the final volume ledger was 4.31 × 10⁻¹⁶. All primary candidate controls missed one or more requirements. The audit can run with the repository files alone and a fresh OUT directory.

~~~sh
R=tools/validation/budget216_arrival_review_20261230
python -B -m pytest -p no:cacheprovider -q "$R/check_assess.py"
python -B "$R/assess.py" "$OUT/review.json"
cmp "$R/review.json" "$OUT/review.json"
~~~
