# Replicate the independent western station check

Complete the [gate and timing records](recheck-guide.md),
[pressure trials](pressure-guide.md) and
[site eligibility check](western-gauges.md) first. Score the two
preselected sites once, after locking the three complete options. Keep
the six original windows. Reserve all protected dates. A separate
temporary folder holds the added locations and every original result
remains intact. Follow the resource and cache checks in those studies.

```sh
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    python -Bu western_freeze.py "$c" base bend rim
done
python -Bu western_freeze.py freeze
```

The original predictions stay unmodified. Compare every stage-monitor
array and all 43 historical conductivity positions before freezing.
The DWR engineering locations are independent of those comparisons.
The hard gate checks include the prescribed stage boundary, transfer
mass, signed on-island exchanges and one part per million tolerance.
The additional instruments have two fixed horizontal observation
positions. For each instrument use the water-board assignment first,
then the CDEC card. Historical DSM2 HYDRO is extracted from the
original saved time steps at these positions and at Collinsville.
The usual study uses NAVD88, checked against each stage card.
A station can differ in vertical intake and bank even after projection.

Preserve the checksum ledger first. Run the sole new network request
script in isolated public retrieval scratch that cannot read the
research packages. It requires the frozen files, observation-free
ledger and the separate issue-time headers. Then score offline.

```sh
python -Bu fetch_western_holdout.py
python -Bu western_score.py
```

The original CDEC cards and dynamic event and hourly endpoints identify
the stations. Use Pacific civil request boundaries and fixed UTC−8 JSON
labels. Event sensor 1 carries feet and event 100 specific conductance.
No data before the issue were requested, so a last-reading comparison
requires a supported issue sample. It cannot guarantee timely delivery.
Hourly chemistry and stage were independently retrieved. The two
durations can share an instrument. Agreement does not constitute
independent replication. Any reported gaps stay gaps.

For each accepted station–date, the mean over the whole window gives
equal weight to that case, independent of the number of quarter-hour
reports. Relative phase is the fitted 12.42-hour tidal lag against
Collinsville. For a historical DSM2 comparison retain all supported
water-level pairs, irrespective of chemistry. For a simultaneous
transfer test require both variables at a location and date. State
the evidence for historical skill separately from the 43-site test.
A comparison against HYDRO water surface cannot answer who better
predicts conductivity, and no paired historical QUAL result was
available here.
