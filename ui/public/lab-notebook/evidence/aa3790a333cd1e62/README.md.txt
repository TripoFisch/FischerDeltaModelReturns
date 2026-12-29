# What changes when the upper and lower currents reverse at different times?

In [the instrument study](../bay_bed_observed_20261229/README.md), the bottom water at Roe Island began moving inland about 34 minutes before the upper water. On the turn toward the sea, the bottom water turned about 17 minutes later. We tested whether the saltier water to the west could account for this pattern, then tested whether accounting for it improves transport in the wider Bay–Delta.

**The pressure difference helped explain the currents. The regional salt calculation still needs work.** No operational settings changed.

## What the measurements tell us

We used nine site-months with simultaneous upper and lower velocities. Given the measured mean speed, we tried to recover the velocity at each depth. The [historical pressure test](head-field.csv) used the conductivity difference between Martinez and Mallard Island. Three USGS periods lacked adequate measured coverage and we lacked an equivalent gradient for the Hudson River site.

| Calculation | Layer error in m/s | Flood timing error in minutes | Ebb timing error in minutes |
| --- | ---: | ---: | ---: |
| Use the measured mean at both depths | 0.07868 | 10.81 | 4.70 |
| Bed stress and mixing alone | 0.05548 | 9.10 | 6.00 |
| Add pressure from a 30 km gradient | 0.05337 | 8.31 | 5.17 |
| Assume immediate equilibrium | 0.05495 | 8.92 | 4.06 |

These are equally weighted second-fortnight site averages on the common measurements. When we required enough earlier readings for a four-hour gradient too, the pressure reference on [that subset](energy-field.csv) averaged 0.05365 m/s. Spending some turbulent energy to mix heavier water upward and using a recent gradient reduced the error to 0.05061. Flood timing improved from 8.38 to 6.59 minutes, ebb from 5.23 to 5.11. At TOL the method missed flood timing by 5.21 minutes against 1.87 and increased speed error by 19%. The measured lower current near slack still exceeded the calculated anomaly by a factor of two on average.

The [Delft laboratory checks](stirring-overview.csv) also separate timing and amplitude. Applying the earlier bottom-speed correction changed both. Restoring the full-cycle speed scale improved the result substantially but none of three new rules predicted both endpoints and travel distance better than the control on both grids.

## What reached the salt gauges?

Each experiment used the same six historical water records, 43 sensor locations and 233 eligible station periods. We used the simulated pressure gradient and withheld all observed currents from this step. Errors in this table are means of root mean squared conductivity errors in µS/cm. The two positions for Port Chicago are kept separate because the station was moved. The control is the earlier margin simulation. The first five starts cover 336 hours. The last covers 332.

| Experiment | Port Chicago nominal | Surveyed position | Regional | Day 14 | Wins over DSM2 QUAL | Wins over holding |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Control | 2,458.06 | 3,608.83 | 433.93 | 434.73 | 14/21 | 96/231 |
| [Circulation driven only by the salt gradient](motion-summary.csv) | 2,447.03 | 3,596.21 | 433.88 | 434.81 | 15/21 | 96/231 |
| [Bed stress and circulation with mixing cost](power-summary.csv) | 2,436.56 | 3,580.04 | 434.25 | 435.83 | 15/21 | 96/231 |
| [Mixing cost with opposing currents only](power-stations.csv) | 2,457.55 | 3,608.41 | 433.92 | 434.73 | 14/21 | 96/231 |

At the 15 locations and starts with a better spatial match, the reference and all eight proposed variants won 10 comparisons against DSM2. Where two flows pass, the calculation keeps a salt difference within the section. The ordinary downstream transport still carries the section mean. A future experiment should check whether the measured contrast can survive passage through the next cell and junction.

These are retrospective calculations. The [separate two-week forecast](../../../docs/lab-notebook/entries/bed-observed-lunar-20261229.json) uses only earlier velocity measurements. For sample coverage, assumptions and checks see [the experiment guide](reproduce.md).
