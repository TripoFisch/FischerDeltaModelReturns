# Older bottles as a check on uncertainty

The practical question is whether an optical estimate made today can be accompanied by a range that holds up when a physical sample is analyzed. Read the [protocol](protocol.md) for the cutoff dates and safeguards. These data are historical. The held-out samples were available to earlier research. None is used to calculate its own range or a range at another site.

The site's existing optical conversion is the center of the comparison. We tried an additive interval, a multiplicative interval and one whose width scales with the square root of the estimate. The last case tests the possibility that the variance increases with concentration. The reference interval reaches from half the estimate to twice the estimate. An interval's score is its width in mg/L, plus a penalty of ten times the distance of an observation outside it. Lower is better. A wide interval has a cost even if it contains every result.

The split holds back 93 of 184 historical bottle and instrument matches. Each gauge contributes the earlier half rounded down to the training pool. A candidate range needs ten previous eligible samples. In the main calculation their collection and analysis dates must both be at least 90 days earlier than the target. The collection-only variant includes some samples with unknown or late analysis. Its apparent support is optimistic. No result establishes publication times.

The output separates each instrument family. A range from a different site uses only that same optical unit and residuals expressed after the regional conversion. The method-restricted comparison additionally requires the laboratory method and therefore cannot be used at an instrument in advance. An outside-exposure case has an estimated concentration beyond the range of estimates used for its interval. Those cases and all accepted extremes remain in the scores.

## Offline reproduction

Use the checkout, NumPy, pytest and import paths from the [laboratory checks](../ssc216_grain_evidence_20261230/README.md). No original responses are needed for this test. The code reads the trusted [screened table](../delta_ssc_field_20261230/samples.csv) and the existing station rules. Use a new OUT directory.

~~~sh
GP=$V/ssc216_bottle_intervals_20261230
export PYTHONPATH="$GP:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$GP"/check_*.py
python -B "$GP/bottle_bands.py" "$OUT/intervals.json"
cmp "$GP/results.json" "$OUT/intervals.json"
~~~

The nominal 80% target is a test of earlier empirical errors. Serial dependence, seasonal differences, sparse measurements, operator changes and separate gauge positions all limit inference. The study does not establish a confidence interval for an individual sensor or a forecast.
