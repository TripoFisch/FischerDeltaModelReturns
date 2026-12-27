# Did the longer weather forecast help on the Willamette?

**Day 14 flow error at Newberg fell from 1,018 to 783 m³/s** when
we replayed ten published starts with two upstream river forecasts
and a longer weather-driven extension. The earlier version that
stopped updating near day ten scored 831. We still underestimated
day 14 flow by 582 m³/s on average. For someone deciding whether
to go fishing, this result gives no estimate of fish presence,
water temperature or catch.

Only the original Sturgeon forecast was issued at Newberg. Both
altered versions are historical tests. The [registered extension](extension.md)
passed the threshold to try different dates. All ten starts
shared one weather sequence. We made no change to the public
forecast or the earlier independent test already in progress.

## Errors against the gauge

Root mean square error in m³/s against [Newberg USGS 14197900](https://waterdata.usgs.gov/monitoring-location/USGS-14197900/).
Each row uses the same observations across all four calculations.
The first two controls are nearly identical after rounding.
The third uses upstream bulletins alone. The last adds only the
changes forecast after those bulletins end.

| Bulletin age | Days after publication | Pairs | Issued | Last reading | Bulletins | Extended |
|---|---|---:|---:|---:|---:|---:|
| At least 1 hour | 10 | 40 | 698 | 698 | 541 | 537 |
| | 11 | 40 | 842 | 842 | 650 | 612 |
| | 12 | 40 | 936 | 936 | 730 | 670 |
| | 13 | 40 | 988 | 988 | 787 | 728 |
| | 14 | 40 | 1,018 | 1,018 | 831 | 783 |
| | 11–14 | 160 | 948 | 948 | 752 | 701 |
| At least 6 hours | 10 | 40 | 698 | 698 | 482 | 479 |
| | 11 | 40 | 842 | 842 | 574 | 538 |
| | 12 | 40 | 936 | 936 | 668 | 607 |
| | 13 | 40 | 988 | 988 | 750 | 688 |
| | 14 | 40 | 1,018 | 1,018 | 813 | 763 |
| | 11–14 | 160 | 948 | 948 | 707 | 654 |

The middle 80% of day 14 errors ran from −1,366 to +137 m³/s in
the first test. With bulletins alone the range was −1,451 to +229.
Although the spread narrowed, average bias worsened from −558 to
−582. With a six-hour delay the extended range was −1,366 to +214.
These are past misses. The 160 pairs on days 11–14 include only 140
different observed times. These bounds cannot predict the uncertainty
in a different storm. [Daily results, both delays and every start](extension.json).

| Starts | Days 11–14, bulletins | Extended | Older bulletins | Older, extended |
|---|---:|---:|---:|---:|
| December 4–9 | 544.13 | 516.74 | 552.77 | 524.43 |
| December 10–13 | 985.54 | 909.79 | 889.66 | 811.01 |

The first split cleared the required 5% improvement by less than
one tenth of a percentage point under the primary rule. Seven of
ten starts improved under both rules. December 6, 7 and 13 worsened.
On December 6, days 11–14 went from 65 to 156 m³/s. Day 9 under
the older bulletin rule also worsened slightly, from 351.86 to
351.90. Earlier predictions remained identical until the first
extended input arrived.

## Why these sources qualify

The [source check](protocol.md) identified long-range predictions
from the [National Water Model](https://water.noaa.gov/about/nwm)
for the two tributary inputs of the [original translation](../river_forcing_20261227/README.md).
NOAA identifies [Salem](https://api.water.noaa.gov/nwps/v1/gauges/SLMO3)
as USGS 14191000 and reach 23791093, and
[McMinnville](https://api.water.noaa.gov/nwps/v1/gauges/MCMO3)
as USGS 14194150 and reach 23796627. Representative coordinates
are 417 m and 1,677 m from each gauge. No exact USGS identifier
was present on the [Newberg entry](https://api.water.noaa.gov/nwps/v1/gauges/NEBO3).
A downstream comparison remains N/A. No forecasts of Newberg flow
were used as inputs.

The Salem reach field left the river name blank. We [checked the
connections](route.md) instead of matching by proximity. The links
from 23791091 and to 23791071 both said Willamette River, both
linked back and all four directions agreed on order seven. A
second upstream reach, 23792215, had the same name but the order
on the return link was three. We did not rely on it for confirmation.

The [saved December 27 cycle](sources.json) includes the station
identities, reach records and the two forecasts from 06 UTC.
All 30 comparisons of four members and their equal mean at 12, 336
and 720 hours across the two reaches agreed within 0.006 ft³/s.
The archived samples were [already captured](../gulf_river_20261227/archive.json).
All changes in the score use m³/s. A gauge link verifies the
identity of the river forecast. It cannot establish flow at a
particular intake or the conditions a fish encounters.

## Forecast timing

The ten origins were December 4–13, 2026. The [checked pairs](../river_forcing_20261227/newberg.json)
end before the prospective test. The original six-hour upstream
[bulletins](../river_forcing_20261227/drivers.json) were selected
using their archived issue times. Exact historical arrival times
at Sturgeon are unavailable. Each branch keeps its earlier
calculation to the last bulletin time. Beyond it, we add the
change in the four-member mean since that time. We use the same
12-hour delay from Salem and two-hour delay from the South
Yamhill confluence. No travel time was fitted here.

We used one cycle initialized at least 18 hours before origin.
All [796 source files](members.json) had archive modification
times 8.95 to 14.12 hours before origin. All ten starts qualified.
The archive's timestamp is evidence of availability at source,
with no guarantee of local delivery. The rule required six hours
of margin for every file. Input selection uses no observed future
changes. Today's archive may contain revised measurements.

## Reproduce

Registered December 27 UTC at `da5cd9c48fcc55d40393c8d88c4f4413dddd9913`.
In this folder run with Python 3.11 or newer, offline.

```sh
python -B upper_reaches.py
python -B extend_flow.py
python -B -m pytest -q ../../../python/tests/test_willamette_extension.py
```

For full raw verification use the saved public captures and original
`fetch.jsonl` receipts as [described for the archive](../gulf_river_20261227/README.md).
Use separate folders for December 27 gauge and reach requests, the
earlier national reference samples, historical byte ranges and any
already cached historical files. Reuse is optional. The collector
uses requests, NumPy and h5py. It validates both byte ranges, reach
IDs and times, recomputes the hashes and verifies the flow chunk.
New downloads have new retrieval times and cannot replace the
frozen receipts. Keep the checked files intact and use a separate
copy for a new retrieval.

```sh
python -B upper_reaches.py stations samples
python -B river_files.py ranges existing
python -B extend_flow.py
```
