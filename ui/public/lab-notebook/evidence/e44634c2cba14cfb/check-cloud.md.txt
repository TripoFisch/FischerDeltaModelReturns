# How much can we learn from the preceding tide?

Start from the [base prelaunch calculation](starting-salt.md). Preserve its time arrays, 43 scoring sites, 8 exclusions, and the same 25 hours of earlier information. At least 20 hours must have coverage. The default foreground uses the transport operator in [water_weights.py](water_weights.py). Each datum is a station-minus-cell conductivity error. The operator follows water parcels and its transpose sends information back to the original inventory. It is a low-order approximation to the actual nonlinear solver. The prescription combines it with the established launch correction only once.

## Reconstruction

Use the same numerical interpreter, packages, prelaunch histories, and private scratch directory as the [study guide](reproduce.md). The hybrid extension is harmless here with no hybrid transport switches set. First process each date with `python -B stress_map.py "$c"`. Then call `python -B stress_cloud.py "$c" $arms` with each line's arm list. The first word below is the label for the [fixed water report](directions.md), not an arm.

```text
datarate controlcloud lag1 lag3 lag6 asof1 asof3
sensorstress plus3 less3 stale omit0 omit1 omit2
strength penhalf penquart peneighth
eqinverse inverse_paired inverse_neutral closedfit_paired
avgchannel cellfit meanfit wholefit
removetide levelonly waveonly phaseclean levelmean
```

Recreate each report with region_review.py, execution.py and new_stations.py. Preserve inputs and predictions before using [cloud_audit.py](cloud_audit.py). Its six launch and location deletions leave out verification data only. The archived arrays must exist for the original inverse, penhalf, levelmean and the [joint marsh case](western-replay.md). A small shift of the target time drops the mismatched edge samples. Check the entire loss profile before deciding. An error in µS/cm is computed as a root mean square deviation at each station and date and then averaged equally. A percent gain is the mean of those relative differences. Positive signed margin in the pair table means a larger Sturgeon error. Emmaton lacks a valid like-for-like target. Port Chicago and Prisoners Point stay in the broader panel.

## Interpretation

A lower objective before launch only assures a closer initial fit. This study gives greater weight to error after launch and to locations that were excluded. The simulated plus or minus 3% offset and timing error represent deliberate perturbations. They do not describe a particular instrument's accuracy. A daily average can help retain the right baseline even when the hydraulic clock is wrong. A calibration gain and a velocity correction are not interchangeable.

