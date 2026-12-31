# Testing a tidal correction before use

The earlier [clock study](../delta_drift_clock_20261231/README.md) compared a measurement to the most recent eligible Sturgeon prediction at its own timestamp. Here we also estimate what the harmonic tide and a local mean would have predicted for that earlier measurement. A training block ends before the 25 hours it predicts and preserves the reporting lag observed at the current start. The estimates are reconstructed from history available by the current start. They are not archived forecasts made on those earlier dates.

## Methods

Each record in coverage.json reports support and absolute error for up to three disjoint 25-hour periods. We require two with at least 12 paired readings spanning 12 hours each. Otherwise the earlier **lasting** estimate stands.

* **amount** uses the median of the fractions minimizing absolute error in the earlier blocks.
* **switch** uses the tide correction if its absolute error was smaller in a majority of those blocks. Otherwise the first day returns to the published simulation.
* **shape_only** estimates the fractions after removing each block mean. It scales the varying part of the correction, retaining the first 25 hours' average correction. Negative concentrations are clipped.

All limits fade away by hour 50 from the model origin. The score uses lead time from publication. A comparison on day 14 must give exactly the same result. The **all** table keeps any missing estimate at the originally issued value. **eligible** includes the holding benchmark where the earlier reading is available.

## Reproduction

Use the previous study's environment and add its directory and this one to PYTHONPATH. Use the same December 31 00 UTC snapshot. PRIOR is the earlier clock experiment's private folder. Choose a new destination.

```sh
python -m pytest -q test_rehearse.py
python lock_rehearsal.py PRIOR STORE/ledger/sf-bay-delta.sqlite NEW_FOLDER
python score_rehearsal.py STORE NEW_FOLDER
```

The lock verifies the prior experiment, including earlier matches, before the separate scorer can see any verification data. The coverage and forecast digests are in seal.json. These trials are retrospective and share dates with the studies that motivated them.