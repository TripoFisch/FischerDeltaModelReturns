# Delta salt inventory check, 26 December 2026

**Enable Rush Ranch only.** The marsh started too fresh. Starting from a
better estimate of how much salt was already there helped even at Second
Mallard, a separate branch whose observations were never used to initialize
the model. The gain shrank after the first day. This finds an initial-state
problem and leaves the cause of longer-term flushing open.

## Matched forecasts 6 to 23 hours ahead

Root mean square error against readings on the same clock. Smaller is better.
Each row uses the trial for that area alone. The first two stations use
salinity (PSU) and the four river stations use conductivity (µS/cm).
The area totals pool the squared errors of all matched readings in that unit.

| Site | Pairs | DSM2 | Sturgeon before | Trial | Hold last reading |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Rush Ranch** | **359** | **2.972** | **2.944** | **0.904** | **0.736** |
| First Mallard | 179 | 3.235 | 3.185 | 0.886 | 0.417 |
| Second Mallard | 180 | 2.685 | 2.683 | 0.921 | 0.953 |
| **South Delta** | **718** | **77.462** | **83.136** | **56.019** | **18.551** |
| Old River at Bacon Island | 179 | 99.208 | 107.842 | 86.057 | 21.892 |
| Middle River | 179 | 17.770 | 18.807 | 18.690 | 21.613 |
| Old River at Highway 4 | 180 | 112.561 | 119.397 | 65.836 | 16.303 |
| Victoria Canal | 180 | 34.106 | 37.377 | 21.708 | 12.879 |

Both trials improved their area in each block, December 11–14 and 20–25.
Only the marsh met the [station limits](protocol.md). Middle River improved
by just 0.12 µS/cm and still missed DSM2 by 5.174% against a limit of 5%.
The improvements at the two South Delta input gauges did not carry far
enough to Middle River. Keep that trial off. No other conductivity station
lost more than 5% versus unmodified Sturgeon in the primary test.

At 24–47 hours the marsh scored 1.117 against DSM2's 2.969 and the South
Delta scored 67.588 against 80.024. At 48–119 hours the respective numbers
were 2.136 against 3.117 and 88.498 against 91.732. Fewer days have long
leads. Holding the last reading won both pooled comparisons in every band.

## Scope and reproducibility

The [method](selection.md) was frozen at 0dbe38bc before running the ten
later issues. First Mallard's USGS input and salinity gauge share channel
489. The river inputs were Highway 4 and Victoria Canal. The Rush Ranch
configuration changes seven connected channels once, then uses ordinary
transport. The water arrays matched byte for byte. The [inventory](inventory.json)
includes the signed change in EC times volume and the solver budget for
every branch. The raw imbalance includes a small water residual at
zero-storage junctions. [The independent sum](branches.py) uses their net
port flows and concentration integrals. The unexplained fraction stayed
below the predeclared 1e-8 of starting inventory.

Run `python score.py` here with the standard library. It checks the archived
[matched rows](matched.csv.gz) and reports all 25 station scores, station
medians, counts, both time blocks, each trial alone, both together and the
originally issued comparisons. Seconds are UTC Unix times. Pair each
nominal target to the nearest reading within 30 minutes after both releases.
The reference and unchanged runs use quarter-hour channel means stored
as float32. Trial values are hourly. Convert salinity via the model's
PSS-78 conversion. The prior reading comes from the archived Sturgeon
snapshot. Missing issued forecasts stay empty, especially beyond 48 hours.
Historical Montezuma scores retain their original mapping. All replay
comparisons there use channel 512.

These are conditional replays on the same archived inputs. For perspective,
**as issued** on the primary pairs, earlier Sturgeon and DSM2 versions scored
3.059 and 3.090 PSU in the marsh and 76.285 and 71.288 µS/cm in the rivers.
New published forecasts must accumulate their own results.

To repeat the expensive solver stage on a Linux runner with the historical
DSS and HDF5 inputs, run `python replay.py REGION CASE LEDGER NEW_WORKSPACE`
in the runner environment once per case (`20261202T0023Z` and
`20261220T0800Z-asof`). Supply the Bay–Delta region directory, the archived
run directory, its regional ledger and a new private working directory.
The script reads checksummed issue histories, saves unmodified states,
and branches from them. The archived runner inputs are separate from the
small scoring files here.
