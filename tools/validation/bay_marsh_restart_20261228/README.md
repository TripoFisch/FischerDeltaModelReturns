# What survives the marsh salt restart?

Three studies registered December 28, 2026 UTC. Five replays isolate the current local First Mallard start, the regional mixing and taper and the six-hour return on branch 491. Each begins with the [historical free solution](../bay_mallard_sections_20261228/README.md). Other modern start corrections remain off. November 2 uses observed boundary information and has 336 hours. November 19 has 332 hours. No historical receipt supported an issue-time start and no matching DSM2 pair is available here. These are retrospective studies only.

## Salinity RMS error at the projected sensors, PSU

| Issue and branch | Hold | 25 h mean | Free | Older broad analysis | Marsh USGS | Reserve First | Separate branches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nov 2 First | 1.117 | 0.877 | 2.535 | 2.410 | N/A | 1.126 | 1.151 |
| Nov 2 Second | 1.008 | 0.951 | 1.681 | 1.553 | N/A | 1.615 | 1.615 |
| Nov 19 First | 0.345 | 0.705 | 1.711 | 1.767 | 1.088 | 1.092 | 1.050 |
| Nov 19 Second | 0.534 | 0.570 | 1.896 | 1.970 | 1.602 | 1.607 | 1.572 |

The existing USGS start lowered the November 19 overall free errors but made things worse on the first two days. At First the error rose from 0.752 to 1.275 and at Second from 1.851 to 2.573. Both were still above holding on day 14 at 1.064 and 1.623. The earlier start lacks prior USGS observations.

At November 2 the new reserve input could supply the missing USGS reading using the existing salinity conversion in reverse, with the same coverage and size checks. By days 11–14 at Second the RMS error was 2.594 against 1.233 for the free solution and 1.373 for holding. On November 19 the two First Mallard sensors gave similar starting corrections. Possible shared instrumentation and the nominal width mismatch limit the independence of this check.

## Why a separate correction did not suffice

The First and Second differences from their model means in the previous tidal day were +3,205 and +655 µS/cm on November 2 and +1,441 and −2,359 µS/cm on November 19. Replacing only the initial change in channel 490 explicitly removed 265 million and 364 million µS/cm·m³ relative to the common correction. It reduced the November 19 overall error at both sites. Yet RMS error in Second minus First increased from 1.016 to 1.026 and from 1.030 to 1.044 PSU. Sign agreement was 69.9% and 69.2% on nonzero pairs. On November 2 the first two days at First worsened from 0.834 to 1.028. Reject the separate correction. Check the paths carrying salt in and out during each direction of flow.

Across the eight independent conductivity sites, 112 daily means qualified in the first window and 58 from five sites in the second. The largest change in site MAE from free to the single reserve start was under 0.2%. Water hashes, input hashes and the pre-issue saved states all matched. All five explicit starting adjustments agreed with independent changes in the cell inventories and the worst absolute unexplained fraction of the EC-volume proxy was below 0.245 parts per million.

## Reproduction

Use Sturgeon 2.1.2 base `511623e1969e0cfd3aa880995c5d1310c82f4379` with earlier local studies. Run `PYTHONPATH=python python -B tools/validation/bay_marsh_restart_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_marsh_restart_20261228/test_wetstart.py`. To regenerate use `solve.py ARCHIVE CASE MODE` in fresh bounded research space. Select frozen-20261204 for nov02 and nov19-frozen for nov19 with reserve and double on each and usgs only for nov19. The deployed regional salt configuration is read from the local tree. The two immutable packages each passed all 53 input checks before and after. Five single-thread processes took 341 seconds at peak memory 6,050,369,536 bytes. Both machines reproduced the summaries. On Windows 154 tests passed and a pre-existing POSIX shell fixture could not execute. The guest required additional archived test fixtures, then passed all 155 checks including that fixture.
