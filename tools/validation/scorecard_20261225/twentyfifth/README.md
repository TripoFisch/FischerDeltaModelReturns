# Delta conductivity and marsh salinity · 27 December 2026

**Adopt the split without extra storage and the 13-channel marsh start.**
The public Delta forecast remains Sturgeon. DSM2 supplies the comparison
and shared inputs as described in [current model](../../../../docs/current-model.md).

## What changed

* The Railroad Cut plume previously mixed with the entire junction
  before reaching Middle River. When 258 feeds junction 121 and both
  144 and 145 draw, exchange the largest equal volumes of cut water and
  other water available between those two outlets in favour of 144.
  The paired loads sum to zero. All water fluxes are unchanged. Any
  reversal or absence of a second inflow restores complete mixing.
  This is a hypothesis about incomplete mixing, not a measured flow
  fraction. The South update also estimates the initial inventory from
  Old River at Highway 4 and Victoria Canal. Both inputs must pass.
  Middle River and Bacon Island supply no readings to the forecast.
* At Rush Ranch, water from two approaches diluted the initial salt
  correction. Extend it from seven channels to 13 with the same one-time
  First Mallard adjustment. Second Mallard remains independent.
  Neither change injects observed values after the forecast starts.
* We rejected the initial slow-exchange hypothesis. Moving the same
  water through a smaller active volume made later forecasts too salty.
  See the [predeclared rules](protocol.md), [initial selection](selection.md)
  and [follow-up decision](follow-up.md). The first ten starts informed
  that second decision. No coefficient was tuned on the five extra days.

## How close were we?

Root mean square error on the first shared starts of December 11–14 and
20–25, 2026. Smaller is better. Hours are from regional issue. The previous
Sturgeon already included the [seven-channel start](../twentyfourth/).
All columns use the same measured values. A constant forecast carries
the last reading forward. Never pool the two units.

| Place | Hours | Pairs | DSM2 | Previous | Combined | Constant |
|---|---:|---:|---:|---:|---:|---:|
| Middle River, µS/cm | 6–23 | 179 | 17.77 | 18.81 | 14.21 | 21.61 |
| | 24–47 | 201 | 17.83 | 19.00 | 15.03 | 22.91 |
| | 48–119 | 363 | 18.13 | 19.84 | 16.52 | 30.72 |
| South Delta, four gauges, µS/cm | 6–23 | 718 | 77.46 | 83.14 | 55.60 | 18.55 |
| | 24–47 | 812 | 80.02 | 85.89 | 67.19 | 18.33 |
| | 48–119 | 1,468 | 91.73 | 97.74 | 87.98 | 22.05 |
| Rush Ranch, two gauges, PSU | 6–23 | 359 | 2.972 | 0.904 | 0.7362 | 0.7361 |
| | 24–47 | 407 | 2.969 | 1.117 | 0.751 | 0.682 |
| | 48–119 | 735 | 3.117 | 2.136 | 1.455 | 0.728 |

At Middle River the median short-window range grew from 6.81 to 14.85
µS/cm, against 6.30 for DSM2 and **55.50 observed**. After removing
each forecast's mean and the corresponding observed mean, error fell
from 15.60 to 13.60. The initial correction alone gave 16.93. The
discarded storage version reached a larger range of 28.86, but its
48–119 hour error rose to 26.95. The two independent South gauges
together went from 77.41 to 61.68 at 6–23 hours, versus DSM2 at 71.27.

At 48–119 hours First Mallard improved from 1.86 to 1.23 PSU and
Second Mallard from 2.38 to 1.65. Hunter Cut improved by 27% while
Grizzly Bay worsened by 1.2%. Two qualifications matter.

* Second Mallard on December 11–14 at 24–47 hours went from 0.481
  to 0.628 PSU. Across both gauges those four starts went from 0.481
  to 0.545. On the later starts the same gauge went from 0.699 to
  0.710 and on the intervening five first starts from 0.508 to 0.514.
  We accepted that local loss given the predeclared pooled second-day
  improvement and consistent long-range gains. Keep checking that phase.
* Carrying the last reading forward still beat both models over the
  South group and the marsh at long range. At Bacon Island DSM2 won at
  long range, 125.52 vs 129.03 µS/cm. We do not claim a Delta-wide win.

## Checks using other starts

Hours 6–23 for Middle River and 48–119 for the marsh. Values in each
column are DSM2 / previous Sturgeon / combined. Keep these windows
separate as they overlap. Changing to the later actual publication clock
gave 58.26 vs DSM2 78.41 for the South group and 1.483 vs 3.135 for
Rush Ranch on the primary dates.

| Start group | Middle River, µS/cm | Rush Ranch, PSU |
|---|---|---|
| Original dates, later start | 17.62 / 18.48 / 14.31 | 3.185 / 2.248 / 1.882 |
| December 15–19, first | 13.56 / 15.44 / 11.61 | 3.100 / 1.773 / 1.239 |
| December 15–19, last | 15.20 / 17.00 / 12.04 | 3.148 / 1.839 / 1.367 |

These are paired replays with shared archived forcing, including
historical inputs on December 15–19. They cannot replace the scores of
issued forecasts or show performance in other seasons.

## Reproduce

Run `python audit.py --all` in this directory. The standard library
checks the CSV digest, clock, unique pairs, inventories and acceptance
limits. The 77,942 rows cover 31 stations and 30 starts. Each row in
`matched.csv.gz` records the regional start, later publication, lead
hour and reading time (timestamps in UTC seconds). Choose the nearest
reading within 30 minutes. Both reading and target must follow both
publications. The observation cutoff is in `inventory.json`. The six
extra stations have no matching issue-time persistence history.
FFFC1 and RYEC1 are salinity in PSU, converted from model conductivity
using PSS-78. All other rows are conductivity in µS/cm.

* `current` is the previous deployed method, `bank` the two South starts
  and split, `marsh` the expanded start alone, `joint` both. `south`
  includes the rejected fringe storage. For the primary Middle River
  rows, `seed` is the two South starts alone and `mix` adds only
  storage. `last` is the last archived reading where available.
* The 160 branch budgets preserve the raw residual, independently
  computed load from the water residual at zero-volume junctions,
  and unexplained difference (worst below 3 × 10⁻¹² of inventory).
  `shifted` is a signed transfer, never an additional source. All five-minute
  water fields kept their original digest. All hourly means were positive.
* For a private rerun with the original Linux archives, use the same
  arguments and Python path as [the prior replay](../twentyfourth/replay.py)
  with `run_trials.py REGION CASE LEDGER NEW_WORK` for both
  `20261202T0023Z` and `20261220T0800Z-asof`. The program checks the water
  hashes and uses the actual pre-publication histories. It exercises
  production routing. If reproducing the rejected variants as well,
  apply `experiment.patch` in an isolated checkout first. That patch and
  `cut.py` are validation only. The public solver contains no storage
  branch. Read the independent DSM2 series at the target quarter hour
  from `base.npz` and each trial at index `lead - 1` in its daily array.
