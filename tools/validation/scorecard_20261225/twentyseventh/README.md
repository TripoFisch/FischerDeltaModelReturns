# What comes back when the tide turns?

**Promote return flow at Rush Ranch. Keep the existing South Delta settings.**
The [plan](protocol.md), [drainage design](river.md) and [return flow design](marsh.md)
precede the comparisons. The control is the [previous promoted model](../twentysixth/).
All numbers below are from the same readings for each model. Smaller root mean
square error (RMSE) is better. Use separate units for the two places.

## Rush Ranch

Channel 491 empties into 522, then draws back from it. Instant mixing
loses the identity of the ebb water. Now a volume in 522 exchanges salt with
that flow in either direction. Its size comes from the last 25 hours of
water volumes. The assumed six-hour mixing time and the volume are estimates.
No additional water or salt enters the model. This change needs usable
First Mallard readings at issue and operates independently of the river split.

| Two Mallard gauges, primary dates | Matched hours | DSM2 | Previous | Return flow | Last reading |
|---|---:|---:|---:|---:|---:|
| Hours 6–23 | 359 | 2.972 | 0.736 | 0.737 | 0.736 |
| Hours 24–47 | 407 | 2.969 | 0.736 | 0.741 | 0.682 |
| Day 3 | 343 | 3.038 | 0.867 | 0.859 | 0.676 |
| Day 4 | 245 | 3.123 | 1.257 | 1.169 | 0.731 |
| Day 5 | 147 | 3.283 | 1.722 | 1.570 | 0.833 |
| Days 3–5 | 735 | 3.117 | 1.212 | 1.137 | 0.728 |

Salinity RMSE in PSU fell 6.23% on days 3–5. Mean bias went from −0.901
to −0.837 PSU. The water still gets too fresh. The gain at First Mallard
was small (1.103 to 1.085). Second Mallard, which supplies no initial
reading, improved from 1.312 to 1.186. For December 11–14 pooled long
error fell from 0.544 to 0.536 and for December 20–25 from 1.360 to 1.272.
Holding the last reading was better at long range. Errors rose a little
on the first two days. The biggest station increase across the four groups
and windows was 1.03% at Second Mallard at 24–47 hours.

## Middle River

| Primary dates | DSM2 | Previous | Drainage trial | Last reading |
|---|---:|---:|---:|---:|
| Hours 6–23 | 17.77 | 14.21 | 12.74 | 21.61 |
| Hours 24–47 | 17.83 | 15.03 | 11.97 | 22.91 |
| Days 3–5 | 18.13 | 16.53 | 17.41 | 30.72 |

Units are µS/cm. With draining banks plus the longer Victoria Canal
start, median 6–23 hour range rose from 14.84 to 24.12 against 55.50
observed and 6.30 for DSM2. Removing each start's mean cut RMSE from
13.61 to 11.53. Mean absolute timing error of the highest matched hourly
reading fell from 3.0 to 1.8 hours and the lowest from 4.4 to 3.4.
On later starts peak timing improved from 2.5 to 2.0 hours but low timing
worsened from 6.5 to 7.1. These are short windows, sometimes truncated
at the ends of a tide.

Long-range bias rose from +10.61 to +12.63. Error rose 5.36% on primary
starts and 12.18% on later starts. Both exceed the agreed 5% limit, with
or without the marsh change. No part of this river trial was adopted.

On December 20–22 starts, days 3–5 flow-weighted conductivity leaving
the cut toward Middle River rose from 451.52 to 473.78. The reverse
direction barely changed (424.25 to 424.55). At the Old River end,
outgoing water fell from 611.95 to 570.36. Check the exchange at that
end and how long water stays in the cut. A follow-up using the marsh
return rule at the 259/96 junction raised 48–119 hour RMSE from 10.65
to 11.21 on the six development starts. It went no further.

## Repeat checks

| Days 3–5 | Rush Ranch, DSM2 / previous / return | Middle River, DSM2 / previous / drainage |
|---|---:|---:|
| Later starts on primary dates | 3.185 / 1.545 / 1.354 | 17.95 / 17.21 / 19.30 |
| December 15–19 first starts | 3.100 / 1.056 / 0.975 | 16.42 / 16.28 / 16.72 |
| December 15–19 later starts | 3.148 / 1.169 / 1.068 | 17.22 / 15.83 / 15.66 |
| Primary, hours after both publications | 3.135 / 1.235 / 1.157 | 18.35 / 16.72 / 17.71 |

These are overlapping December replays, including previously studied dates,
shared forcing and historical water from the later case for December 15–19.
The repeated starts test sensitivity to issue time. Check other seasons
separately. The live forecast record keeps its original scores.

## Reproduce

Run `python decisions.py --all` here with standard Python. It verifies
the clocks, control and water hashes, all 90 inventories and the limits.
Each run also checked positive finite hourly channel means, verified the
full water digest before and after transport and separately integrated
residual tracer flux at zero-volume junctions. The worst unexplained
difference was below 1.5 × 10⁻¹² of starting inventory.

* `matched.csv.gz` holds 77,942 matched station hours at 31 stations for
  30 starts. The previous archive supplies DSM2, the observed values,
  last readings and the control (its `marsh` column). Here `current` is
  that control, `marsh` is promoted, `river` and `both` failed. FFFC1 and
  RYEC1 use PSS-78 salinity in PSU. Other sites use conductivity in µS/cm.
  Six sites lack a matching starting reading for persistence.
* With the private Linux inputs and repository `python` on `PYTHONPATH`,
  run `python run_trials.py REGION CASE LEDGER NEW_WORK` for each of
  `20261202T0023Z` and `20261220T0800Z-asof` using separate directories.
  Then run `python pair.py DEC02_WORK DEC20_WORK` to rebuild both
  `matched.csv.gz` and `inventory.json`. Only the replay uses `banks.py`.
