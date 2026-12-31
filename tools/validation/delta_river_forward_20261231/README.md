# A future test at Mossdale and Freeport

The [historical turnover screen](../delta_river_turnover_20261231/README.md) selected one of four rules. The same rule used different pairs of flow gauges on the San Joaquin and Sacramento. We recorded the original forecast, all earlier controls, the seven upstream tests and four turnover alternatives at 89 future targets at each receiving station. This supplement was locked at 11:45:21 UTC on December 31. The first eligible measurement must be later than 12 UTC.

At Freeport the two upstream fits did not both pass, so the primary forecast kept its previous estimate. At Mossdale both upstream fits passed. The excess rule changed 40 of 89 targets. These counts measure the opportunity to learn from the coming observations. They say nothing about the accuracy of the change.

## Grading

Use the environment of the [four-station check](../delta_flow_forward_20261231/README.md), adding delta_river_signal_20261231, delta_river_turnover_20261231 and this folder to PYTHONPATH. Retain the four prediction files and their checksums. The first three were reconstructed exactly before writing the new file. The scorer compares the original and drift files with the new file and checks the flood digest against the registered value. It will refuse an early evaluation. Verify the third file separately with score_flood.py.

```sh
python -m pytest -q test_transfer.py
python score_transfer.py ../delta-tide-outlook/predictions.json ../delta-drift-forward/predictions.json ../delta-river-forward/predictions.json fdmr.sqlite new-report.json --through 2027-01-14T12:00:00Z
```

Use the same settled observation copy for all comparisons. Keep missing targets visible and avoid counting the same launch more than once. Only the post-noon portion of publication day one was available. There is no claim of a complete first day or independent replication.
