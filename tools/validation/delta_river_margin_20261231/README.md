# How strong are the apparent wins?

This is an audit of the [two-river correction](../delta_river_turnover_20261231/README.md) on 24 overlapping historical starts with 14 days of observations. It measures sensitivity to weighting and potential missing readings. It does not certify any sensor or identify a bad record.

The earlier [drift uncertainty analysis](../delta_drift_margin_20261231/README.md) defines the tests on repeated observations, date omissions and hypothetical perturbations. This study repeats them and adds two checks. First weight each historical release equally. Then remove each release in turn. A station passes only if it keeps a positive advantage under both changes and also passed every previous stress test. One release is insufficient to test removal. A date block covering every observation is also insufficient. Unsupported experimental starts keep the issued Sturgeon value. Holding is compared only where a prior reading exists.

## Reproduction

Use the [two-river setup](../delta_river_turnover_20261231/README.md), adding its directory, delta_drift_margin_20261231 and this folder to PYTHONPATH. The earlier measurement archive must end at December 31 00 UTC. There is no access to the new prospective submission.

```sh
python -m pytest -q test_river_margin.py
python river_margin.py STORE ../delta-river-turnover NEW_FOLDER
```

Compare summary.csv with the individual sites in details.csv. Each versions.csv row gives the number of predictions that changed against the selected comparison, local RMS errors in µS/cm and signed gains in squared units. A positive gain means a smaller mean squared error. Excluding reports the effect on remaining data if this entire release is omitted. Values in tie_percent are mathematical bounds using adverse signs consistent across repeated readings, with no assertion that the gauges have this error.

Most releases span only a few dates, so these checks cannot separate changes in weather, release, flows and station coverage. A retained gain is useful evidence for another test. It does not remove the selection bias from developing a method on the same historical period.
