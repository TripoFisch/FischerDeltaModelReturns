# Frozen channel 491 choice

At the junction of 491 with 522 the flow reverses. In the development
water (December 5–10), 86% of the volume entering 491 at this end came
in when 522 was the only feeding branch. On reversal the slough water
previously entered the whole receiving flow immediately. Some ebb water
can stay near the mouth and come back on the following flood. For the
regional mechanism see the [Suisun Marsh conceptual model, physical processes](https://sitesproject.org/wp-content/uploads/references/REF21/_Ch11_AquaticBiologicalResources/Siegel_et_al_2010_Tidal_CM_Chapter_1_Phys_Proc.pdf#page=27).
It does not supply a local return fraction or time scale.

## Exchange

Reserve part of the existing wet volume in 522 for that return flow.
Set it to the difference between mean and minimum volume in 491 over
the same 25 hours as the salt start, limited to half the minimum
volume in 522. Take it uniformly from the cells of 522, each initially
at its own concentration. Exchange water only for throughflow between
these two branches. Use the supplying branch's share of total junction
supply times the other's draw. A well-mixed volume V displaced by Q dt
exchanges a fraction 1 − exp(−Q dt/V) of its concentration contrast.
Subtract the exact inventory change from the receiving flux. Use the
original full volume for the reported concentration. Allow the retained
water to mix back toward the local mean on a six-hour time scale.
This is an estimated residence time. The net salt adjustment is zero.
Activate with the First Mallard start only. Leave 491's original
longitudinal dispersion and water trajectory intact.

## December 5–10 development

First starts. Values are salinity RMSE in PSU. Compare on the same
hours within each column. Day three needs particular attention.

| Change | Hours 6–23 | 24–47 | Day 3 | Day 4 | Day 5 | Days 3–5 |
|---|---:|---:|---:|---:|---:|---:|
| Deployed | 0.538 | 0.472 | 0.485 | 0.657 | 0.911 | 0.706 |
| Drainable banks in 491 | 0.536 | 0.462 | 0.504 | 0.644 | 0.853 | 0.682 |
| Excursion mixing in 491 | 0.526 | 0.470 | 0.522 | 0.643 | 0.811 | 0.669 |
| Return volume in 491 | 0.540 | 0.453 | 0.527 | 0.685 | 0.882 | 0.713 |
| Return volume in 522 | 0.536 | 0.463 | 0.519 | 0.626 | 0.802 | 0.660 |
| Double volume in 522 | 0.536 | 0.460 | 0.540 | 0.632 | 0.754 | 0.648 |
| Volume in 522 with six-hour mixing | 0.536 | 0.464 | 0.512 | 0.591 | 0.753 | 0.627 |

Select **the return volume in 522 with six-hour mixing**. The development
errors for days 3–5 fell from 0.704 to 0.671 at First Mallard and from
0.709 to 0.580 at Second Mallard. The daily effect is uneven. Retain
the [predeclared decision rules](protocol.md). No change to solver inputs.
