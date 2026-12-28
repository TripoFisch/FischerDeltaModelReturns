# The salt difference between First and Second Mallard

Three studies registered December 28, 2026 UTC. Two unchanged 553-channel historical controls now carry passive quarter-hour samples along channels 489 and 490. The first replay began November 2 at 08 UTC and spans 336 hours. The second began November 19 at noon UTC and spans 332 hours. The boundaries differ. These are historical diagnostic controls with the original restart, predating the local branch restart work. The archive cannot establish real-time availability of the reserve gauges or support a paired DSM2 comparison at these points.

## Salinity RMS error in PSU

| Start | Site | Pairs | Last reading | Tide fit | Free | Initialized |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Nov 2 | First | 1,332 | 1.117 | 0.974 | 2.535 | 2.410 |
| Nov 2 | Second | 1,344 | 1.008 | 0.984 | 1.681 | 1.553 |
| Nov 19 | First | 1,310 | 0.345 | 0.991 | 1.711 | 1.767 |
| Nov 19 | Second | 1,328 | 0.534 | 0.699 | 1.896 | 1.970 |

The initialization improved both stations on November 2 and worsened both on November 19. At the latter start it missed day 14 by 2.369 and 2.556 PSU RMS over the available 80 quarters. Holding gave 0.410 and 0.435. The provisional USGS First Mallard observation uses a separate scale. For November 19, its initialized error was 3,018 µS/cm versus 881 for the hold. The November 2 hold was unavailable there.

## Position and branch order

Allowing any concentration from the lowest to the highest of the six sampled positions at each time gives an optimistic bound. Even then the initialized RMS errors were 2.195 and 1.334 PSU on the first run and 1.500 and 1.680 on the second. All exceed the held errors. First Mallard observations exceeded every sampled value at 1,277 of 1,332 and 1,000 of 1,310 times. Both First Mallard sites fall outside the nominal channel half width. A different position alone along the same sampled section is unlikely to resolve this.

Second minus First averaged −0.913 and −0.305 PSU in the paired observations. The initialized controls gave +0.674 and −0.048, with only 18.8% and 63.8% sign agreement on nonzero observations. The first control's largest sign error persisted for 219 consecutive quarter hours. Do not swap branches, change sign convention or infer a salt flux from these differences. The next question is whether the upstream salt deficit persists under a supported change of restart.

## Reproduction

Use the Sturgeon 2.1.2 local checkout based on `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the preceding local observation studies. Run `PYTHONPATH=python python -B tools/validation/bay_mallard_sections_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_mallard_sections_20261228/test_sections.py` from the model tree. To reproduce samples use `capture.py PATH_TO_ARCHIVE nov02` with frozen-20261204 and `capture.py PATH_TO_ARCHIVE nov19` with nov19-frozen in empty bounded research scratch with the matching native build. The extraction verifies the original water and prediction hashes, eight held stations and both mass checks with less than one part per million unaccounted. All 53 files per archive matched before and after. Two concurrent replays took 345 seconds and peaked at 2,393,141,248 bytes. The summaries were verified locally and on the guest, where 118 tests passed.
