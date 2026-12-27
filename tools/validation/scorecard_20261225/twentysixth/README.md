# Rush Ranch salt loss and Middle River conductivity · 27 December 2026

**Promote the marsh change alone.** Two channels now start with a gradual
transition in conductivity. In the western approach the previous tidal
day's current also sets how far salt mixes. This reduces the loss of salt
on each of days three through five. Simply carrying the latest reading
forward still beats both models there. The new Middle River trial captured
more of the tidal cycle but left too much salt in the river after two days.

See the [decision rules](protocol.md) and [settings](selection.md) recorded
before this evaluation. The starting point is the [previous split and
13-channel adjustment](../twentyfifth/). The marsh change fades that
adjustment into 522 and 515. The fitted dispersion length in 522 ranged
from 1.47 to 1.75 km, computed afresh at each issue. Neither water flow
nor salt boundaries change. No observation enters after issue.

## Same hours against the gauges

Root mean square error on the first paired starts of December 11–14 and
20–25, 2026. Smaller is better. The first four columns of errors compare
the same observations. The constant forecast repeats the last reading
available at issue. The fifth column compares the rejected river change
alone. Days here count from issue in 24-hour intervals. Some records end
early, so later days have fewer pairs.

| Site and lead | Pairs | DSM2 | Previous | Promoted | Constant | River trial |
|---|---:|---:|---:|---:|---:|---:|
| Rush Ranch, day 3 (PSU) | 343 | 3.038 | 1.004 | 0.867 | 0.676 | 1.004 |
| Rush Ranch, day 4 | 245 | 3.123 | 1.540 | 1.257 | 0.731 | 1.540 |
| Rush Ranch, day 5 | 147 | 3.283 | 2.067 | 1.722 | 0.833 | 2.067 |
| Rush Ranch, days 3–5 | 735 | 3.117 | 1.455 | 1.212 | 0.728 | 1.455 |
| First Mallard, days 3–5 | 366 | 3.511 | 1.227 | 1.103 | 0.460 | 1.227 |
| Second Mallard, days 3–5 | 369 | 2.668 | 1.649 | 1.312 | 0.920 | 1.649 |
| Middle River, 6–23 h (µS/cm) | 179 | 17.77 | 14.21 | 14.21 | 21.61 | 11.69 |
| Middle River, 24–47 h | 201 | 17.83 | 15.03 | 15.03 | 22.91 | 11.34 |
| Middle River, 48–119 h | 363 | 18.13 | 16.52 | 16.53 | 30.72 | 17.81 |

First Mallard supplies the starting conductivity. Second Mallard is an
independent check. The average shortfall across the pair fell from 0.67 to
0.51 PSU on day three, 1.33 to 1.04 on day four, and 1.94 to 1.59 on day
five. Across both gauges days 3–5 improved in both date blocks. Error
fell from 0.601 to 0.544 and from 1.639 to 1.360 PSU. The short December
13 start was an exception, up from 0.52 to 0.56 over 14 pairs. Initial
6–23 h error barely changed (0.736 PSU), then improved from 0.751 to
0.736 in hours 24–47. Across the 31 stations, four windows and four
start groups, the largest increase was 0.94% at Second Mallard on the
later starts at 6–23 h. At GZL the long error still exceeds DSM2.

## Why the river change stays out

With slowly exchanging bank water in Railroad Cut and a longer starting
correlation along Victoria Canal, the median 6–23 h range at Middle River
rose from 14.85 to 27.97 µS/cm. The observed range was 55.50, DSM2 6.30.
Removing each window's mean, RMSE fell from 13.60 to 10.64. The new
calculation recovered 32% of the missing range. But over hours 48–119
the mean overestimate rose from 10.60 to 13.56 µS/cm. The four starts
of December 21–24 all got worse. Long error rose 7.8% on first starts and
16.1% on later starts. Combining this with the marsh change also failed
the 5% limit. The published solver retains the previous split and
Victoria Canal settings. Its median range is 14.84 µS/cm.

## Other starts and clocks

Each cell shows DSM2 / previous / trial. The marsh column tests the
promoted change. The Middle River column tests the rejected river change.

| Starts | Rush Ranch 48–119 h (PSU) | Middle River 6–23 h (µS/cm) |
|---|---|---|
| Later on the primary dates | 3.185 / 1.882 / 1.545 | 17.62 / 14.31 / 11.38 |
| December 15–19 first | 3.100 / 1.239 / 1.056 | 13.56 / 11.61 / 7.37 |
| December 15–19 evening | 3.148 / 1.367 / 1.169 | 15.20 / 12.04 / 7.90 |
| Primary, hours after both publications | 3.135 / 1.483 / 1.235 | 16.55 / 12.89 / 9.70 |

These are overlapping replays with shared forcing and previously studied
dates. December 15–19 uses historical water inputs from the later archive.
Keep these results separate from issued forecasts and check other seasons.

## Reproduce

Run `python decisions.py --all` here with standard Python. It verifies
the clock, previous water hashes, all 90 inventories and the promotion
limits. Each replay also checked all hourly channel means for positive
finite values, verified the full water digest before and after transport
and separately integrated residual tracer flux at zero-volume junctions.
The worst unexplained difference was below 3 × 10⁻¹² of starting inventory.

* `matched.csv.gz` holds 77,942 station hours. Pairing, observation cutoff,
  last readings and DSM2 are identical to the [previous audit](../twentyfifth/).
  `current` is that audit's `joint`, `river` and `both` are rejected trials,
  and `marsh` is promoted. FFFC1 and RYEC1 use PSS-78 salinity in PSU.
  All other stations use conductivity in µS/cm. Six sites lack a matching
  issue-time reading for persistence.
* With the original private Linux inputs and repository `python` on
  `PYTHONPATH`, run `python run_trials.py REGION CASE LEDGER NEW_WORK` once
  for `20261202T0023Z` and once for `20261220T0800Z-asof`. Use separate
  work directories. Then run `python pair.py DEC02_WORK DEC20_WORK` to
  regenerate the paired file and `inventory.json`. The bank experiment
  in `banks.py` runs only in the replay.
