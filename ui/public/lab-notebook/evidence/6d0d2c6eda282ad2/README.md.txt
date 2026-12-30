# How much information is in a pair of optical readings?

Three linked tests use the earlier [screened laboratory records](../delta_ssc_field_20261230/README.md) at Benicia and Mallard. These are historical checks of measurement support. None measures the error of the live model.

## What was compared

- [Collection timing](protocol.md) separates changing turbidity during a station visit from differences between two instrument heights. Every considered USGS 80154 pair had no more than 15 minutes between samples. A complete optical comparison additionally needs one approved, unqualified 63680 FNU measurement at each of the two heights and each sampling time. The earlier site and height checks and source digests are reused. No CDEC observations are substituted.
- [Physical sample reconstruction](proportions.md) asks how well knowing the concentration of one bottle and the two optical readings would recover the other bottle. The baseline repeats the known concentration. This is a conditional test on a visit. It has no forecast horizon. The reverse reconstruction divides by the ratio. The second measurement is not used to train a local relationship.
- [Uncertainty and abstention](uncertainty.md) tests rules for keeping the original estimate when one height cannot be confidently distinguished. Unchanged visits count in the error. The hypothetical percentage stresses at the two heights are independent of those applied to the laboratory results. They do not establish sensor accuracy.

On the logarithmic scale the observed lower signal at the lower sampling time minus the upper signal at the upper sampling time is exactly the average of the two simultaneous lower-minus-upper contrasts plus the change in the two-height average between those times. This identity holds for either sampling order. A site with weak vertical separation can be dominated by the time offset. The reported fraction uses the sum of the absolute time changes divided by that sum plus the sum of absolute vertical effects. It is neither a fraction of sediment mass nor a share of variance. A ratio of two FNU readings at the same station is a dimensionless indicator. It does not establish a conversion between FNU and mg/L.

The primary laboratory comparisons retain extremes as well as omissions of one visit at a time. The Mallard error is particularly sensitive to one previously investigated extreme. The original [quality review](../delta_ssc_field_20261230/quality.md) explains why an unusual observation alone is insufficient grounds for deletion. Omission lists follow the original chronological supported sample pairs. They do not imply independence between nearby visits. The uncertainty report summarizes the worst omission relative to the unchanged reference, so positive means worse.

## Offline reproduction

Use the authoritative WEB directory from the earlier [field source receipts](../delta_ssc_field_20261230/sources.json). For each site this test reads only ts-SITE.json and inst-SITE-*.csv from that directory, with the original accepted laboratory rows in the repository. Use the sediment study's Python environment and a new private OUT directory. No network is needed.

~~~sh
V=tools/validation
O=$V/ssc216_optics_20261230
export PYTHONPATH="$O:$V/delta_ssc_field_20261230:$V/delta_holland_mud_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$O/check_offsets.py" "$O/check_bottle.py" "$O/check_prudent.py"
python -B "$O/offsets.py" "$WEB" "$OUT/offsets.json"
python -B "$O/bottle.py" "$WEB" "$OUT/proportions.json"
python -B "$O/prudent.py" "$WEB" "$OUT/uncertainty.json"
cmp "$OUT/offsets.json" "$O/results.json"
cmp "$OUT/proportions.json" "$O/proportions.json"
cmp "$OUT/uncertainty.json" "$O/uncertainty.json"
~~~
