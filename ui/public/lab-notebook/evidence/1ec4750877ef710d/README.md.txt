# What changes when the river rises?

At Newberg the operational model largely carries the latest measured flow
forward. We replayed ten published forecasts with changing flow from two
upstream locations. On days 2–5, error fell from 112 to 58 m³/s on the
first six starts and from 174 to 84 m³/s on the last four. A storm still
left very large errors near the end of the second week.

This is a historical trial at one river gauge. The public map has not
changed. There is no verified direct forecast at Newberg from the external
source we checked. No competitor result or fishing forecast follows from
this test.

## What is available upstream?

The [source plan](protocol.md) checks the December 27 captures.
[NOAA's NWPS](https://api.water.noaa.gov/about/api) supplied a USGS identifier
and flow forecast at five of six gauges. Each forecast has 37 six-hour
points after retrieval and ends at 12:00 UTC January 5, about 220 hours
later. The screen used the forecast field labelled Flow in thousands of
cubic feet per second. The primary field reports river height.

| NWS station | Sturgeon USGS site | Match in the captured files | Location in this study |
| --- | --- | --- | --- |
| [SLMO3](https://api.water.noaa.gov/nwps/v1/gauges/SLMO3) | 14191000 | 38 values | Willamette at Salem, upstream |
| [MCMO3](https://api.water.noaa.gov/nwps/v1/gauges/MCMO3) | 14194150 | 39 values | South Yamhill at McMinnville, upstream |
| [NEBO3](https://api.water.noaa.gov/nwps/v1/gauges/NEBO3) | 14197900 | USGS field blank, no forecast points | Newberg, verification gauge |
| [CANO3](https://api.water.noaa.gov/nwps/v1/gauges/CANO3) | 14200000 | 39 values | Molalla, joins below Newberg |
| [AURO3](https://api.water.noaa.gov/nwps/v1/gauges/AURO3) | 14202000 | 39 values | Pudding, joins below Newberg |
| [WSLO3](https://api.water.noaa.gov/nwps/v1/gauges/WSLO3) | 14207500 | 39 values | Tualatin, joins below Newberg |

The [Bonneville forecast](https://www.nwrfc.noaa.gov/xml/xml.cgi?id=BONO3&pe=QI&dtype=b&numdays=10)
had 37 dam **inflow** forecasts. Sturgeon needs releases below the dam.
The discharge query returned observations only. Neither supplies that
boundary. The [Lower Columbia download](https://www.nwrfc.noaa.gov/downloads/rvfs/notice/README.txt)
sample lacked the two upstream stations.

The [adapter](../../../python/fdmr_adapters/nwrfc.py) accepts an exact gauge
and office match, checks issue, generation and receipt before use, and
keeps each issue separate. Both live and historical runner calls returned
the five curves in temporary storage. The Newberg call returned no source
so the regular fallback remains available. No running forecast job requests
these inputs. Detailed dates, URLs and hashes are in [sources.json](sources.json).

## How far off were the forecasts?

The [travel plan](travel.md) uses archived [NWS forecasts from Iowa State](https://mesonet.agron.iastate.edu/request/hml.php)
at Salem and McMinnville. Shift their changes 12 and two hours respectively
and add them to the Newberg reading available when Sturgeon ran. We checked
the ten stored observation snapshots, original publication times, error
totals and 951 matched pairs. These are starts on December 4–13, ending
before the verification cutoff of December 27 at 06:00 UTC. Several starts
forecast the same events. The first six and last four overlap in time.

Each entry is root mean square error in m³/s. Smaller is better.
The trial uses forecasts issued at least one hour before the model
origin. The last column requires six hours. Both use a 24-hour maximum
issue age. All ten starts had both drivers under each rule.

| Starts | Days from publication | Pairs | Issued | Last reading | Trial | Older inputs |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Dec 4–9 | 1 | 144 | 32.30 | 32.31 | 29.70 | 30.35 |
| | 2–5 | 214 | 111.94 | 111.94 | 58.17 | 61.71 |
| | 6–10 | 119 | 209.97 | 209.97 | 144.18 | 147.57 |
| | 11–14 | 96 | 646.67 | 646.67 | 544.13 | 552.77 |
| Dec 10–13 | 1 | 94 | 67.44 | 67.44 | 42.91 | 39.03 |
| | 2–5 | 140 | 174.41 | 174.41 | 83.56 | 80.76 |
| | 6–10 | 80 | 624.19 | 624.19 | 477.84 | 424.65 |
| | 11–14 | 64 | 1273.10 | 1273.10 | 985.54 | 889.66 |

The one-hour trial reduced pooled error on each of 14 days. It improved
9 of 10 starts on day one, 9 of 10 on days 2–5, and 8 of 10 in each
later band. For December 4, days 11–14 worsened from 150 to 302 m³/s.
The December 13 forecast worsened from 62 to 86 m³/s on days 2–5.
The six-hour cutoff also lost on December 4 at days 2–5.

Across the ten starts, day 14 had 40 paired targets. The trial's pooled
error was 831 m³/s against 1,018 for the issued model. The individual
start errors ranged from 97 to 1,471 with a median of 558 m³/s. The
published range was 86 to 1,702 with a median of 725. Those ranges
describe this small history. They are not calibrated prediction intervals.
The last change arrived 234.4–239.4 hours after publication in the primary
trial. Holding the final value for the remaining days leaves a substantial
gap in our weather guidance. Full [daily errors and spread](results.json)
include the minimum, median and maximum across starts.

Iowa State preserves issue times. We could not confirm the exact delivery
times of those past bulletins independently. Both age checks passed the
predeclared thresholds. This earns [one prospective test](prospective.md).
This simplified translation omits storage, intervening tributaries and a
separate travel time down the South Yamhill. It measures flow at a gauge.
Fish habitat, tides and water temperatures still require independent tests.

## Reproduce

Use the repository containing this directory. The underlying model for the
registered studies was 5d1ece07f7f177b3ca485f0a8d2efd9f9adec423. From
this directory run the following with Python 3.11 or newer.

```sh
python -B -I travel.py
```

This uses [the issued upstream series](drivers.json) and [checked pairs](newberg.json).
The paired record gives UTC seconds for target and observation plus
issued and measured discharge. The independent held reading is stored per
start. The script checks original history digests and recomputes both
decisions and the complete result file.

To re-extract, run [extract.py](extract.py) with the runner store directory
and an unused output path. It reads the production archive in query-only
mode. The original ledger is needed for this verification. Subsequent
measurement revisions can break the control checks. [sources.py](sources.py)
takes the raw capture directory and a new output filename. It expects the
original responses named in the receipt and a fetch.jsonl containing those
receipt objects with their filename in the name field. Current NOAA replies
change and will not reproduce earlier issue times. Use the original HML CSV
with the recorded hash and `travel.py --raw PATH` in a disposable checkout
without drivers.json or results.json to regenerate those files. Run
[adapter tests](../../../python/tests/test_nwrfc.py) with the Python package
installed. All test fixtures are offline.

[seal.py](seal.py) is reserved for the prospective study. Its inputs are the
Columbia ledger, the saved December 27 NOAA captures and an unused destination.
It accesses no future measurements. Keep the sealed file unchanged.
