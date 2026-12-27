# Frozen Railroad Cut choice

The [last trial](../twentysixth/) kept the same fraction of each cell
slow right through low water. On days 3–5 of the December 20–22 starts,
the flow-weighted conductivity delivered by the cut at junction 121 rose
from 451.51 to 477.19 µS/cm. The reverse direction changed by less than
1 µS/cm. Isolating bank exchange increased the long Middle River error
in all four groups. Extending the Victoria Canal start on its own reduced
the long error but hurt the first day. Keep the latter fixed at 75 km
through channels 152 and 153 for every drainage trial. Keep the existing
gate on both South starting measurements. Middle River is never an input.

## Geometry and transfer

In channels 258 and 259 let L and A be the minimum and mean cell water
volume over the preceding 25 hours. As in the previous trial the broadest
slow share is f = clip(1 − L/A, 0, 0.5). During transport let V denote
current wet volume. Use a submerged margin of fV/2 plus an upper shelf
of min(fV, max(V − L, 0))/2. The upper shelf empties at and below L.
The equal split is a modelling assumption. No bank survey or observation
of lateral flux is implied.

Hold the smaller of old and new bank volumes out of the mobile solve.
Falling water returns to the current and newly wetted volume fills from
the arriving current. Relax the contrast toward the conserved mean with
the previous six-hour time scale. Return the full mean including stored
water. Use neither new water nor a concentration adjustment after issue.

## Choice on December 5–10

All figures are µS/cm. Compare the same hours with the same gauge values.
The early median swing on the six morning starts was 34.50 at the gauge.

| Calculation | 6–23 h swing | 6–23 h RMSE | Later starts 6–23 h RMSE | 48–119 h RMSE | 48–119 h bias |
|---|---:|---:|---:|---:|---:|
| Deployed | 12.17 | 14.03 | 13.09 | 13.21 | +5.62 |
| All slow water above L, capped at fV | 19.34 | 9.14 | — | 10.89 | +5.84 |
| Half submerged, half draining | 19.31 | 8.68 | 10.29 | 10.65 | +6.40 |
| Two thirds submerged | 19.47 | 8.50 | 10.03 | 10.60 | +6.61 |

The evening all-draining run used all water above L without the fV
cap. The corresponding morning errors were 9.15 and 11.10.

Choose **half submerged, half draining**. Moving to two thirds buys only
0.06 µS/cm at long range and increases the positive bias. Full drainage
reduces bias further but loses the evening swing (17.33 vs 19.88 for
the equal split, with 41.50 observed). Keep the existing junction split.
Check the [recorded limits](protocol.md) before changing any forecast.
