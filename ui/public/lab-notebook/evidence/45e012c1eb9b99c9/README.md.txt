# What can these bottles tell us about the optical gauges?

The original campaign selected USGS total suspended sediment concentration, code 80154. The reported size-analysis method was used on 214 of 416 accepted bottles. That label tells how the concentration was determined. The selected response gives no numerical concentrations of sand and fines separately. A prediction of two particle populations would need independent size-resolved measurements to test each component. This archive cannot tell us whether such measurements are available elsewhere.

The reporting limit of 1 mg/L does not say how accurate each result was. Of the 415 bottles with a laboratory analysis date, the median wait between collection and analysis was 167 days. Public availability could have been later still. Sampling intervals have start times but no end times in these records. All samples were collected between the 07 and 16 hours, in fixed Pacific standard time. The results cannot be assumed to describe night conditions.

## Three checks

* [Laboratory evidence](protocol.md) uses nine original concentration responses, the retained result identifiers and their reported depths. The metadata retain Pacific standard and daylight labels separately.
* [Time matching](clock.md) compares 184 exact matches against complete windows from the same agency response. The most favorable window is a deliberately optimistic bound. Any observation within the converted envelope has zero residual under this bound. In real time neither the future observations nor the later laboratory result are available.
* [Same-visit checks](neighbors.md) compare the ratio of measured concentration to the existing converted value at two places. A value above one for Holland divided by Old River means Holland would need the larger relative correction on those visits. None of their accepted visits fell on the same date. The looser seven-day pairs may have experienced different water. Within each comparison a visit is used at most once.

The optical conversions do not use conductivity. Readings from different optical units are never interchanged. These tests use the earlier historical development observations. They do not score the hydrodynamic model or change a sensor feed.

## Offline reproduction

From the project root, set WEB to the original local folder in the [source receipts](../delta_ssc_field_20261230/sources.json), and OUT to a new empty private directory. Use the same Python environment as the [original study](../delta_ssc_field_20261230/README.md) with pytest and NumPy. The scripts test response digests before use. No network is required.

~~~sh
V=tools/validation
GA=$V/ssc216_grain_evidence_20261230
export PYTHONPATH="$GA:$V/delta_ssc_field_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$GA"/check_*.py
python -B "$GA/grain_audit.py" "$WEB" "$OUT/methods.json"
python -B "$GA/grain_clock.py" "$WEB" "$OUT/clock.json"
python -B "$GA/neighbors.py" "$WEB" "$OUT/neighbors.json"
for key in methods clock neighbors
do
  cmp "$GA/$key.json" "$OUT/$key.json"
done
~~~

The clock results display signed errors as converted minus measured concentration. Each interval's original score uses only its own complete cases. Partial windows never count as favorable matches. The pair comparison reports natural ratios, not proposed corrections to the model.
