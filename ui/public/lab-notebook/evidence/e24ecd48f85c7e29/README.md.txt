# Check whether the Sacramento sampling law transfers to Vernalis

This was an independent location test of sampling variation. The candidate used the same procedure and factors as [Freeport](../ssc216_freeport_scale_20261230/README.md). The San Joaquin River station is upstream of the optical intake at Mossdale. Its measurements cannot be assigned to that intake.

The run halted before scoring. Two separate result identifiers shared one activity on 24 March 2026. They both belong to a multiple-vertical collection. The test treated the full station selection as if all activities must identify a single result. The issue is ambiguous grouping for the purposes of this study. It is possible to publish more than one result under a single activity.

## Reproduction

Use the same checkout, private WEB directory and Python paths as the Freeport law comparison. The original report raises a ValueError with the message “Ambiguous primary key”. No external.json file should be produced. The independent [method check](../ssc216_vernalis_single_20261230/README.md) reproduces the stop before quantifying the available support.

~~~sh
A=tools/validation/ssc216_vernalis_transfer_20261230
export PYTHONPATH="$PWD/tools/validation/ssc216_freeport_scale_20261230:$PWD/$A:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$A/check_transfer.py"
python -B "$A/transfer_station.py" "$WEB" "$OUT/external.json"
~~~
