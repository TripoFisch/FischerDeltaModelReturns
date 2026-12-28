# A fortnight at two marsh stations

Registered December 28, 2026 UTC. Compare the latest measurement with the average of the preceding 25 hourly observations, a two-day harmonic fit and a two-week fit. See the three registered plans for periods and eligibility. The trial uses unflagged reserve records at First Mallard (FFFC1) and Second Mallard (RYEC1). Neither the solver nor DSM2 has matching runs on all 25 starts. These scores test station benchmarks only.

Each series supplied 25 overlapping 08 UTC starts from October 26 through November 19, 2026, with 14 supported days each. At least 18 of 24 hours must match. None qualified by receipt time. These results describe historical measurement-time replays. Treating the 350 pairs per site as independent weather events would overstate the evidence.

## RMS error of daily averages

| Station and measure | Lead | Hold | 25 h mean | Short fit | Fortnight fit |
| --- | --- | ---: | ---: | ---: | ---: |
| First, PSU | All | 1.059 | 0.852 | 0.885 | 1.102 |
| Second, PSU | All | 0.970 | 0.735 | 0.759 | 1.047 |
| First, PSU | Day 14 | 1.502 | 1.271 | 1.307 | 1.504 |
| Second, PSU | Day 14 | 1.256 | 1.101 | 1.143 | 1.403 |
| First, °C | All | 1.441 | 1.640 | 1.702 | 2.174 |
| Second, °C | All | 1.215 | 1.348 | 1.398 | 1.933 |
| First, °C | Day 14 | 2.117 | 2.255 | 2.294 | 2.776 |
| Second, °C | Day 14 | 1.774 | 1.876 | 1.917 | 2.469 |

The 25-hour mean reduced the day-14 90th percentile absolute salinity error from 2.05 to 1.76 PSU at First and 1.98 to 1.47 PSU at Second. Keep this additional comparison for future research. The two-week fit failed. Water temperature needs a way to follow the changing background heat budget. With the latest reading, day-14 temperature errors at the 90th percentile reached 3.46 and 2.86 °C.

## Habitat inputs

All 350 observations per branch were in the same white sturgeon salinity band and temperature class. The green sturgeon rule put 31 First Mallard and nine Second Mallard station and lead pairs outside the specified temperature and salinity bounds. All four methods classified all days as within bounds. Week two accounted for 21 and seven misses. Neither species passed the registered evidence rule. This is a check on daily environmental inputs. It cannot predict fish presence or catch.

## Reproduction

On Sturgeon 2.1.2 base `511623e1969e0cfd3aa880995c5d1310c82f4379` with the prior local reserve study, run `PYTHONPATH=python python -B tools/validation/bay_mallard_outlook_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_mallard_outlook_20261228/test_outlook.py` from the model directory with the project dependencies. Both workstations reproduced both files. The guest ran 94 tests in the combined check, taking five seconds with 100,438,016 bytes peak memory.
