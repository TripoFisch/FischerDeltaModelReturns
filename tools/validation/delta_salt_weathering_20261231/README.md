# Does a recent choppy period call for a wider forecast range?

Read the [first range test](../delta_salt_bands_20261231/README.md) for the forecast, measurement matches, units and definition of interval score. This is a second look at the same starts, with three alternative rules decided together. No new forecast observations enter the fit.

For each station start, reconstruct hourly medians of the historical signal after removing a fitted tide. Compare the size of hour-to-hour changes over the last 50 hours with changes over the whole record. In scales.json, ratio is the recent value divided by the whole record value. The measure is root mean square change, with a neutral ratio if the earlier series is constant or too few recent pairs exist. Duration is an empirical time scale in hours. Look for the first lag at which the mean squared change reaches the variance of the full series, or take the longest supported lag if there is no such crossing. This is a description of the gauge record. Without stationarity it cannot identify a physical mixing time.

* Local multiplies the earlier residual range by a factor that starts at the recent ratio and relaxes exponentially to one over 50 hours.
* Cap stops that range growing beyond the earlier static half width.
* Relax blends the local and static half widths. The weight on static is lead time divided by lead time plus duration. It starts at zero and reaches one half when the two times are equal.

All three forecasts have the same center. A station beats both controls when its interval score is lower than the static and the original residual range scores on the same set of observations. A summary row passes when that happens at more than half the stations and mean coverage lies from 85% to 95%. Each test uses both forecast pair and distinct measurement weights.

## Reproduction

Use the same environment as the earlier test, also adding the earlier band directory and this one to PYTHONPATH. FIRST contains the original private widths. Verify the earlier digest in receipt.json and the digest of the three new rules before checking observations. The scoring program also verifies every earlier station metric.

```sh
python -m pytest -q test_relax.py
python relax_widths.py STORE/ledger/sf-bay-delta.sqlite TURNOVER/forecast.jsonl FIRST NEW_FOLDER
python score_widths.py STORE TURNOVER NEW_FOLDER
```

The private run writes one object per line in scales.jsonl. The public scales.json stores the identical 790 objects in order as one JSON array. The digest in receipt.json refers to the line-delimited file before conversion.
