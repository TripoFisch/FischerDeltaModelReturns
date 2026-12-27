# Where does the Delta forecast beat a constant reading?

**Seven of 24 complete salt records**, up from six. Mossdale moved
ahead. The median station error is still 43% larger than holding the
last reading. Sturgeon had smaller error than DSM2 in 30 of 31 records,
up from 28. Sixteen wins exceeded 5%. Port Chicago is the remaining
primary loss at 3,315.63 versus 3,313.05 µS/cm. The two comparisons
ask different questions.

We score root mean square error on the same measured hours. Each series
gets one vote, regardless of its unit or number of readings. Of the
14 records away from all starting meters and the co-located First
Mallard salinity feed, 13 beat DSM2. Four of those wins exceeded 5%.
Seven records lack a complete archived last reading. None is counted
as a win against holding steady.

| December starts | Hours paired | Wins vs DSM2, before → now | Wins vs last, before → now | Largest error increase in a station lead band |
|---|---:|---:|---:|---:|
| 11–14 and 20–25, first | 23,192 | 28 → 30 | 6 → 7 | 1.79% |
| Same dates, later | 19,570 | 29 → 28 | 5 → 6 | 1.88% |
| 15–19, first | 17,595 | 29 → 29 | 9 → 9 | 2.96% |
| 15–19, later | 17,585 | 27 → 29 | 7 → 7 | 3.48% |
| Four Dec 26 starts, short check | 506 | 23 → 23 | 11 → 12 | 0.06% |

These are overlapping historical replays on shared archived inputs.
Some inputs predate the starts by several days. Other starts precede
the archived hold, so these are not independent as-issued forecasts.
The short check has just 142 different readings. Counting lead from
publication gives 29 primary wins against DSM2 and seven against the
last reading. No individual increase exceeded the 5% limit on either
clock. The [prospective inlet check](../twentyninth/) remains separate.

## What changed in the solver

* Grizzly Bay now starts channels 572 and 573 using a 25-hour window
  ending six hours before issue. Compare measurements with the same
  hours of the unadjusted calculation. Retain only surviving CDEC
  records already written by issue. Skipping overwritten data can
  understate coverage. Nine primary starts had enough data. Error fell
  from 2,264.51 to 1,896.61 µS/cm against DSM2 at 2,248.52. The gauge
  now helps set initial conditions. Its result is no longer a test at
  an unused gauge. The map still uses the Bay layer in the handoff.
* Hood, Walnut Grove and Georgiana Slough must agree on the direction
  of the starting error. Apply only the smallest shared amount along
  the lower river. Six primary starts qualified. Leave Freeport alone.
  The [upstream trial](river.md) raised Freeport error 39% in the
  short check. The [lower river trial](branches.md) passed.
* Start the [Cross Channel](cross.md) with the channels meeting its
  Delta end, and Turner Cut with the channels at the river junction.
  The respective errors fell from 30.77 to 26.45 and from 67.68 to
  56.05 µS/cm. Holding steady still scored 7.61 and 38.75.
* At Mossdale include channel 17 in the starting reach. The
  [inflow fallback](mosssupply.md) uses a measured local 25-hour mean
  when the precomputed Vernalis input has already been constant for
  that long and stays constant in the supplied forecast. Any change
  in the input takes priority. Six primary runs used this proxy.
  Error went from 108.31 to 101.13 with the compact start, then to
  78.03 µS/cm with the fallback. DSM2 scored 113.63 and holding
  steady scored 100.04. Monitor whether this survives fresher forcing.
* The [additional tests](liberty.md) at Liberty and Emmaton failed.
  See the [combined decision](selection.md). No output is adjusted.
  All changes affect initial salt inventory or incoming concentration.
  Water, hydraulics, the reference calculation and historical forecasts
  are unchanged.

## Sutter Slough still reverses too often

The December gauge never went negative in the two windows. Higher
resistance in Miner Slough reduced tidal error but made the downstream
mean too low. No geometry change passed all the checks.

| Dates | Gauge samples | Wrong signs, DSM2 / released / trial | Sutter RMSE in m³/s, same order | Mean error, released → trial |
|---|---:|---:|---:|---:|
| Dec 5–10 | 576 | 95 / 99 / 96 | 45.09 / 45.23 / 42.62 | −14.13 → −17.43 |
| Dec 15–25 | 1,056 | 257 / 257 / 248 | 50.74 / 50.84 / 47.57 | −17.95 → −20.50 |

The trial raised Manning roughness by 25% in channels 388–390.
It improved the discharge win count against DSM2 from one to three
and two to three respectively. Recomputing transport on that water
alone cost the conductivity comparisons at Georgiana and Walnut Grove,
gained Port Chicago and reduced the primary count from 28 to 27.
No independent survey supports that roughness change. Scaling widths
and wetted perimeters at Elk Slough (375–378) by 1.5 reduced early
Sutter reversals to 91 but lost three level comparisons. Scaling by 0.5
gave 101. Increasing resistance by trial and error would leave the
mean deficit unresolved. Check simultaneous flow and head on the two
sides of the fork. Preserve the possibility of real upstream flow.

## Audit

Run `python audit.py` here with the standard library. It checks all
78,448 rows against the previous two archives, inventory
accounting, the primary decisions and all station lead bands. The
largest unexplained residual is below 1.3 × 10⁻¹² of initial inventory.
The [protocol](protocol.md) documents how these decisions were made.

* In `matched.csv.gz`, `banks` is the previous release. `shoal` uses
  Grizzly alone. `front` includes the rejected upper river input.
  `north` uses the shared lower river and the compact gate.
  `inland` includes the Liberty and Emmaton extensions. `miner` is
  the changed hydraulics alone on the primary starts. `joint` is
  the combined salt start and `verified` also tests the held inflow.
  The issue, meter, paired reading, last value and DSM2 are fixed.
* For the released solver, run `python reproduce.py REGION CASE LEDGER NEW_WORK`
  with the Linux runner, the repository Python packages on the import
  path and each [original input archive](../twentyfourth/). Use a new
  directory per case. The [earlier pairing routine](../twentyeighth/pair.py)
  shows the channel mean convention and the two salinity conversions.
  The first array row is one hour ahead. The recent group uses keys
  26 through 29 for the four chronological starts.
* Run `python water-scores.py` with NumPy for [all flow and level
  errors](water-scores.csv). The [archive](water-trials.zip) includes
  the common quarter-hour observations. `base` is released water, `miner`
  is increased resistance, `elk` and `bank` are wider and narrower
  Elk Slough. Level errors remove station means. Flow retains its sign.
