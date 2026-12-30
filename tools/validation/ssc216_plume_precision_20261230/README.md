# Advection at the precision limit

Use the [moving-energy setup](../ssc216_mixing_plume_20261230/README.md) unchanged. The fractional method transfers the outgoing part of an energy inventory in one debit and partitions that amount by relative discharge. Subtraction gives the amount moving across the second face. Arithmetic underflow can still round a trace, but advancing the two faces together prevents withdrawing more than the total available. No concentration, observed level, numerical tolerance or operational function is changed.

guard.json reports the old arithmetic failure under the original law as well as comparisons with matching output for every original case that finished. Before comparing the concentrations, both sample times and site labels must agree. The first six cases on 2 November and all ten cases on the other two starts were available for this check. Results without a complete original case appear in the separate incomplete list.

## Reproduction

Retain the original PLUME directory with the incomplete 2 November series. Prepare an empty PLUME2 directory. Choose a new non-existing directory DIAG for the separate reproduction of the stop. OUT must have room for two new files. These commands use a CPU environment with IEEE binary64 subnormal values enabled.

~~~sh
PR=$V/ssc216_plume_precision_20261230
export PYTHONPATH="$PR:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$PR"/check_*.py
for d in 10-18 11-02 11-19
do
  python -B "$PR/precise.py" "$W" "$INPUTS" "$PLUME2" "$d"
done
python -B "$TP/grade_plume.py" "$OBS" "$PLUME2" "$OUT/results.json"
python -B "$PR/guard_record.py" "$W" "$INPUTS" "$DIAG" "$PLUME" "$PLUME2" "$OUT/guard.json"
cmp "$OUT/results.json" "$PR/results.json"
cmp "$OUT/guard.json" "$PR/guard.json"
~~~

The complete comparison covers 17,745 station times in 14 observed station periods. The records are historical development runs. The measured quantities used to score the model are optical readings converted to approximate sediment concentration. The conversion adds uncertainty. The forecasts and observations have not been adjusted to compensate for these tests. Historical water inputs may include revisions.
