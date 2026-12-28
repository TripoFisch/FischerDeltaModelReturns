# Testing two tidal indicators during a lull

Two studies registered on December 27, 2026 UTC. Both applied a stricter check before extending a recent open indication. They prevented some false openings but failed to keep both types of error down. Keep the present rule unchanged.

The [initial activity study](../bay_cross_channel_20261227/README.md) considered holding the prior open position for up to eight hours since strong flow. The two new methods require an expected lull at the last reading and at least two strong predicted hourly flows in the next eight. One samples the preceding lunar day at the corresponding phases. The other fits a trend and tidal components with periods of 12.4206 and 23.9345 hours to the preceding week. The gate threshold remains 30 m³/s in either direction. A missing estimate preserves the existing rule.

| Indication | Missed active windows | False openings | Total errors | October false openings | November false openings |
| --- | ---: | ---: | ---: | ---: | ---: |
| Existing rule | 626 | 6 | 632 | 4 | 2 |
| Extend through slack | 34 | 45 | 79 | 29 | 16 |
| Previous lunar day | 154 | 17 | 171 | 13 | 4 |
| Weekly tidal fit | 389 | 17 | 406 | 11 | 6 |

There were 3,011 overlapping starts with later observations, of which 2,590 had strong flow. Of the 631 starts where extension changed the indication, the lunar method had sufficient data on 615 and the weekly one on 587. In July to September every evaluated start led to activity, while December supplied 49 quiet periods. October and November were the two months with both outcomes. At November 19 noon UTC the prior day missed the coming strong flow while the weekly fit anticipated it. A single event cannot determine a general gate rule.

The measurements come from the same historical CDEC DLC discharge archive. No starts qualified with recorded receipt times. Strong flow only indicates activity. An independent operations log is still needed.

Run `PYTHONPATH=python python -B tools/validation/bay_gate_tide_20261227/verify.py` in the Sturgeon 2.1.2 project environment at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the earlier local changes. Use `test_slack_tide.py` for the three synthetic checks. The two controls matched the preceding study in every month. The workstation and guest agreed. The guest verified the stored scores and ran 118 tests in six seconds with peak memory of 101,191,680 bytes.
