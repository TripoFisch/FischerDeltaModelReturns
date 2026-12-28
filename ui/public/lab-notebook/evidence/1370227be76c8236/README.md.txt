# Can a change at Colusa give Wilkins Slough advance warning?

27 December 2026 UTC. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` and the preceding local watershed repairs. Four registered studies. The only implementation retained is an optional two-gauge calculation for research in `python/fdmr_plugins/river_routing/incoming.py`. No routine forecast calls it.

## The short lead matters most

Water level and discharge changes take time to travel the 40.5 km from Colusa to Wilkins. Use the last downstream reading and add the change already observed upstream since one transit before the cutoff. Use the existing wave clock and pre-April sections from [the arrival test](../bay_arrivals_20261227/README.md). Stop at the last known change. The travel time ranged from 8.09 to 11.63 hours. This is guidance for discharge on a forward-flowing reach with little extra inflow. It cannot track a salt parcel or anticipate a new release.

All errors below use m³/s, on identical hourly measurements through the first transit. April and November were development cases. The other archive spans May through October and includes all six months. December covers only the end of the November archive.

| Month of issue | Starts | Pairs | Hold RMS | Wave RMS | Hold MAE | Wave MAE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| April | 72 | 606 | 12.504 | 6.282 | 7.525 | 3.218 |
| May | 96 | 942 | 3.126 | 2.118 | 2.293 | 1.477 |
| June | 120 | 1,080 | 1.712 | 1.208 | 1.240 | 0.933 |
| July | 124 | 1,116 | 1.190 | 0.929 | 0.862 | 0.714 |
| August | 124 | 1,120 | 1.357 | 0.802 | 0.978 | 0.621 |
| September | 120 | 1,200 | 1.294 | 0.873 | 0.959 | 0.670 |
| October | 124 | 1,334 | 1.008 | 0.817 | 0.688 | 0.616 |
| November | 92 | 915 | 7.641 | 2.657 | 3.307 | 1.324 |
| December | 10 | 97 | 5.897 | 2.528 | 3.877 | 1.683 |

All 882 issue anchors were available. Four warm-season targets were missing in the first transit and 112 in all hourly pairs. No supported lead-group RMS increase exceeded 1.64% in any pooled archive across delays and full-start checks. Under a six-hour measurement delay the RMS over the next six hours fell from 21.38 to 8.68 in April, 2.57 to 1.59 in the warm season and 12.20 to 3.99 in the November archive. No source was already exhausted at issue. The lag tests emulate delays and cannot determine actual delivery times.

Full 336-hour starts number 16, 652 and 46 respectively. Matching all available hours on those starts gave RMS changes of 91.92 to 85.82, 20.67 to 20.18 and 68.57 to 67.78. The terminal flow is held for most of that span. Six-hour starts overlap. Historical USGS readings can include revisions. These are replays, with no claim of independent performance on issued 14-day forecasts.

## After a short archive ends

The November 24 18 UTC file in [the provider study](../bay_sacramento_20261227/README.md) contains 15 future CNRFC hours. All native and joined values remain identical through that time. After it, finish passing the nearest upstream changes using the upstream joined inputs known by issue, then freeze at the last change. Only observed history is available above Bend. A further 0.46 hours of the Keswick signal remained at cutoff.

| Site | Hold RMS | Existing fallback RMS | Wave RMS | Change over 191 hours, m³ |
| --- | ---: | ---: | ---: | ---: |
| Bend Bridge | 9.95 | 10.24 | 10.33 | −122,595 |
| Colusa | 22.88 | 16.90 | 14.63 | −2,607,148 |
| Wilkins Slough | 30.54 | 22.73 | 18.43 | −3,404,806 |

Volumes integrate change in each input using trapezoids every 15 minutes. These are successive gauges, so never add the three differences as water supplies. Colusa worsened from 14.06 to 17.39 RMS in hours 169–206 against fallback. Reject a blanket extension. The single issue and unknown historical telemetry latency do not establish an advantage over the provider beyond its available data.

## Reproduce locally

Use the model Python environment with NumPy, the neighboring study folders and the original archived regional settings. Run `PYTHONPATH=python python -B tools/validation/bay_wilkins_20261227/verify.py` from the model root and `python -B -m pytest python/tests/test_river_incoming.py` with the same import path. The 17 tests include signed volume, fractional timing, malformed input, missing observations and future-reading sentinels. The transfer calculation first reproduces the earlier two seasons, including lead groups, then tests the other archive. `transfer.json` and `tail.json` retain paired counts, bias and adverse results. Re-extract with `summer.py /srv/fdmr-compute` in an empty bounded research work directory using the hash-verified read-only nov19-frozen file. Its extraction took one second and peaked at 29,503,488 bytes.

The first Linux run verified both reports, then stopped at test collection because an older test harness had not been staged. Both reports and all 67 checks passed after including that harness. The unit took 13 seconds and peaked at 99,844,096 bytes. The workstation reproduced both reports and passed 34 checks. All four plans remain alongside this report.
