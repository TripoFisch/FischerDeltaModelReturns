# Carrying the salt start along the supply path

Two tests registered December 28, 2026 UTC. Node 399 was the dominant supply to Second Mallard in the [end flux study](../bay_marsh_flux_20261228/README.md). The first test fades the second correction through 491. The second carries it along 491 and then fades it over 522. Both preserve the starting geometry, drying limits and existing tidal return volume. The subsequent transport equations and water are unchanged.

## Quarter-hour salinity RMS errors in PSU

| Issue and branch | Held | Single start | Separate 490 | Fade over 491 | Fade over 522 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nov 2 First | 1.117 | 1.126 | 1.151 | 1.188 | 1.229 |
| Nov 2 Second | 1.008 | 1.615 | 1.615 | 1.631 | 1.666 |
| Nov 19 First | 0.345 | 1.092 | 1.050 | 0.991 | 0.930 |
| Nov 19 Second | 0.534 | 1.607 | 1.572 | 1.411 | 1.205 |

On November 19 the longer taper reduced the initial 48-hour error at Second Mallard from 2.587 to 0.792. On November 2 that change raised it from 0.904 to 1.282. By days 11–14 the longer taper hardly changed the Second Mallard error, from 2.594 to 2.566 on the earlier start and 1.411 to 1.416 on the later start.

Longer tapering reduced the RMS error of the branch difference from 1.016 to 0.982 on November 2 and 1.030 to 0.850 on November 19. The predicted sign agreed in only 71.8% and 74.5% of nonzero pairs. Neither taper qualified. The larger gain came when the two initial discrepancies had opposite signs. Two historical cases cannot establish a rule from that pattern.

The broad taper changed the added EC-volume from 65.89 to 53.79 billion µS/cm·m³ and from 28.85 to 11.17 billion. Every total residual stayed below 0.245 parts per million. The largest change in RMS at any supported independent station was under 0.27%. See the attached results for the other baselines and day 14. No matching DSM2 was available. November 2 had observed future boundary information. November 19 has a 20-hour final day. No operational receipts qualified and the reserve gauges supplied the start.

## Reproduction

On Sturgeon 2.1.2 base `511623e1969e0cfd3aa880995c5d1310c82f4379` with the earlier local work, run `PYTHONPATH=python python -B tools/validation/bay_mallard_supply_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_mallard_supply_20261228/test_supply.py`. For the archived replays, run `path_start.py ARCHIVE CASE ARM` with the two [earlier archives](../bay_marsh_restart_20261228/README.md), cases nov02 and nov19, arms short and long in isolated research scratch. All 53 files in each archive matched before and after. Four runs took 345 seconds, peak memory 4,789,530,624 bytes.
