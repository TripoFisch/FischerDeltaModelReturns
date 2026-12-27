# Did the December gain hold up at other times of year?

**No. At day 14, holding the latest Newberg flow was closer.**
The longer forecast missed by 69.72 m³/s, compared with 57.80
for a held reading and 70.80 for the original river calculation.
The [earlier December result](../willamette_extension_20261227/README.md)
came from ten overlapping runs of one storm. A separate test
on ten nonoverlapping summer and autumn periods changes the
decision. Leave the longer extension out of production.

## How big were the misses?

Root mean square errors in m³/s at [USGS 14197900](https://waterdata.usgs.gov/monitoring-location/USGS-14197900/).
Each row compares identical measurements. The two calculations
use upstream forecasts at Salem and McMinnville. The first holds
each bulletin's last value once it ends. The second continues
with the change in the four-member National Water Model mean.
There is no matching published Sturgeon forecast or verified
downstream competitor in this test.

| Days ahead | Pairs | Held reading | Bulletins | Extended |
|---|---:|---:|---:|---:|
| 1 | 39 | 18.68 | 17.66 | 17.66 |
| 2–5 | 159 | 27.57 | 21.17 | 21.17 |
| 6–10 | 189 | 30.11 | 24.22 | 24.22 |
| 11–14 | 153 | 42.32 | 40.62 | 39.58 |
| 14 alone | 38 | 57.80 | 70.80 | 69.72 |

The primary comparison allowed gauge readings at least two hours
old and bulletins at least an hour old. With six hours required
for both, day 14 errors were 49.56, 64.55 and 64.22 respectively.
The middle 80% of extended day 14 errors ran from −103 to +5 m³/s
in the primary test. The average miss was −37. With older inputs
the range was −86 to +10. Negative errors mean too little flow was
predicted. These ranges describe only the 38 hours sampled at this
lead. [Daily scores, bias, error ranges and all starts](results.json).

| Starts | Days 11–14 | Held | Bulletins | Extended |
|---|---:|---:|---:|---:|
| June–August | 76 pairs | 33.36 | 17.26 | 18.47 |
| September–November | 77 pairs | 49.60 | 54.63 | 52.70 |

Only June 16, July 6, October 15 and October 30 improved on the
bulletins over the last four days. October 30 improved from 41.55
to 26.91 m³/s. November 15 worsened from 101.33 to 102.38.
The same six starts got worse with the longer reporting delay.
The early improvement relative to holding is worth preserving as
evidence for the **separate** original bulletin experiment. Its
prospective predictions remain sealed.

## What was actually available

The three plans were recorded on December 27 UTC at
`d3c7d7a58e553bc375a945265d0a8a873b2ec40d`. No December readings entered these tests.

1. **Fixed dates.** The [first check](protocol.md) required complete
   observations and both input choices on the 1st and 15th at 18 UTC.
   None of twelve starts qualified. Of 16,010 samples, 4,013 were
   exact-hour provisional readings. Only two starts had all 56
   targets. Neither had all four bulletin selections. We retained
   this failure and the [original support table](support.json).
2. **Alternative coverage.** The [new plan](availability.md) tested
   midnight starts with no reference to their errors. Among 169
   potential dates, 141 had the previous 24 hours of bulletin requests
   covered. Of those, 20 had all measured targets. We required 51 of
   56 measurements, at least two per day and three on the last day,
   with both input choices. This left 94 candidates. Choosing the
   earliest available and skipping overlaps yielded five per block
   with 540 unique measured times. See the [selection record](windows.json).
3. **Independent test.** The [locked comparison](confirmation.md)
   used every selected period, no interpolation of missing observations
   and all 760 [archived forecast files](members.json). Their modification
   times preceded the starts by 8.81–9.16 hours. Earlier files packed
   all reaches together. After the initial range check detected
   that layout, the reader verified the chunk boundaries before
   decoding both layouts. No contents from a missing range were used.
   [Iowa State](https://mesonet.agron.iastate.edu/request/hml.php)
   supplies historical bulletin issue times. Exact local receipt
   remains unknown. The gauge version check also cannot guarantee
   the time a reading reached a local archive.

## Reproduction

From this directory with Python 3.11 or newer, check the saved
observation versions, bulletins, windows and all forecasts offline.

```sh
python -B season_cases.py
python -B season_windows.py
python -B season_score.py
python -B -m pytest -q ../../../python/tests/test_willamette_seasons.py
```

For a full reconstruction add the path of the nine original
responses to each of the first two commands. The original
`fetch.jsonl` has one [receipt](support.json) per line with the
response key added as `name`. The archive ranges also require
requests, NumPy and h5py. Run `python -B season_guidance.py ranges existing`
to verify the original ranges or retrieve them if absent. The
last argument is an optional reuse location supplied as a directory
path. A new download changes retrieval times. Run in a separate
copy, preserving the original receipts. Earlier versions of gauge
observations may no longer be available.
