# Was the low observation isolated?

Use the original [capped intervals](../delta_salt_weathering_20261231/README.md) without recalculating a forecast or discarding any readings. Compare only conductivity, in µS/cm. A low miss means the station measured less than the bottom end of the proposed interval. A high miss means it measured more than the top end. Inside includes the boundaries.

In sequences.csv a sustained miss belongs to a run of three or more on the same side in one forecast. An isolated miss has a reading inside the range on each side of it. Break a run when adjacent observations exceed the indicated gap in hours. The remaining misses include pairs, opposite-side neighbors and events near an edge. Neither classification establishes that a sensor worked or failed.

Pair gives each forecast and observation match unit weight. Reading gives each station and observation time a total weight of one divided across **all** eligible forecasts using that observation. Mass is the total weight of the misses on that side. Rates within a row use this mass as their denominator. Blank rates indicate no miss on that side. ALL pools sites for each window. The station rows show whether one location dominates. The support file includes the original denominator.

Controls agree when the last reading, issued Sturgeon and DSM2 all missed on the same side as the candidate. Hold closer compares absolute errors. First6, through12 and through24 are cumulative fractions by time after publication. Bias is the candidate minus the observation on the selected misses. It is conditional and cannot measure error over all forecasts.

## Reproduction

Use the environment for the previous study, adding its directory and this one to PYTHONPATH. Keep the frozen verification store at December 31 00 UTC. ADAPTED contains the prior interval arrays.

```sh
python -m pytest -q test_salt_tail.py
python salt_tail.py STORE TURNOVER ADAPTED NEW_FOLDER
```

The check reproduces the original model comparison and the preceding station totals and tail fractions. Repeated readings can appear in more than one window. Frequency and gaps in this matched forecast record may differ from the native sampling rate.
