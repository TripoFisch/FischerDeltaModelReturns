# How much of a change lasts into tomorrow?

The [short-term experiment](../delta_salt_edge_20261231/README.md) applied the same adjustment at every station with adequate observations. Here, we estimate how much of a short shift has usually persisted through the following tide at that station. Gauges share a method but each forecast uses its own history.

For every earlier transition, take either the latest six-hour signal relative to the preceding 25-hour median or half the difference from the same six hours a tidal day earlier. Compare with the difference of adjacent 25-hour medians. Everything used in learning is earlier than the new forecast. The historical tide was fitted once per issue. These fitted histories are training data.

The recent and phase estimates each have two forms. The ls suffix denotes least squares through the origin. Middle takes the median of ratios with a nonzero denominator. Limit each estimate to zero through one and use the smaller slope from the two chronological halves only if it beats predicting no change in both halves. Joint carry takes the smaller same-direction adjustment of both least squares rules. It uses zero if they disagree. A zero weight always means the earlier turnover estimate.

## Reproduction

Use the same setup as the preceding experiment with both source directories on PYTHONPATH. FIRST is its original private prediction directory. Check the two earlier file digests, reconstruct each of the original 875 comparisons and freeze the new forecasts before scoring.

```sh
python -m pytest -q test_carry.py
python carry.py STORE/ledger/sf-bay-delta.sqlite TURNOVER FIRST NEW_FOLDER
python score_carry.py STORE TURNOVER NEW_FOLDER
```

Response lists one record per station start. Blocks counts the usable transitions. Zero includes cases lacking a supported recent change. For the station and summary tables use the definitions from the previous experiment. All winning counts refer to stations. The changed column counts matched predictions that moved. The preceding control for each new rule remains the [turnover estimate](../delta_river_turnover_20261231/README.md).
