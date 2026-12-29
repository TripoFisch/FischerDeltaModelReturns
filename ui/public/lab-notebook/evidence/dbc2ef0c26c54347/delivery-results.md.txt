# The November error was chiefly in mean concentration

The original release and the combined changes use the same gate
operating inputs. Their radial positions respond to modeled pressure
and flow. An initial check requiring the realized positions to be
identical stopped at this distinction. The final driver records
every difference rather than discarding such runs. No observation
or predicted value changed. On November 2 the shallow paired
geometry changed the open/closed state at 84 of 4,032 five-minute
steps, compared with 349 on August 19, 375 on September 3, none
on October 3, 113 on October 18 and 510 on November 19. These
are binary model states and not an operator log.

## Where the additional squared error came from

At each station the squared residual sums exactly to the part
from 25-hour mean errors (weighted by sample count) and deviations
inside each block. Changes in those two terms can oppose each other.
A share over 100% means the mean error got worse while variation
got better. End blocks and gaps are included in the first result.
The second shifts every boundary by 12.5 hours.

|November 2, paired shallow island|Samples|Original RMSE|New RMSE|Share in means|Shifted|
|---|---:|---:|---:|---:|---:|
|Roaring River|1,344|1,019.0|1,181.0|114.5%|112.0%|
|Other side of gates, same gauge|1,344|1,011.4|1,175.1|113.1%|111.0%|
|National Steel|1,341|704.7|751.2|108.8%|124.7%|
|Roaring River days 3–5|288|676.6|873.1|116.4%|115.2%|
|National Steel days 3–5|288|331.9|353.7|49.2%|137.3%|

Conductivity and error are in µS/cm. The conclusion for the
full window and for Roaring River on days 3–5 survives dropping
the largest individual change, removing blocks with fewer than
80 valid readings, changing the block origin and lowering the
assumed floor 0.3048 m. National Steel on days 3–5 fails that
stability test. At Roaring River on November 19 the original
sparse file has only 328 samples and no complete 80% block.
The later supplemental record was kept out of this experiment.

## Which water moved?

|November 2|Inflow Mm³|Outflow Mm³|Inflow proxy|Outflow proxy|Roaring River bias|National Steel bias|
|---|---:|---:|---:|---:|---:|---:|
|Original|32.72|17.85|6,787|6,652|−411|−58|
|Turns|30.93|17.45|6,706|6,587|−481|−128|
|Shallow island|32.35|17.63|6,513|6,398|−658|−223|
|Together|30.51|17.24|6,391|6,291|−769|−332|
|With lower floor|30.62|17.27|6,379|6,280|−777|−343|

The directional water totals use every 300-second mean discharge
at the downstream face of channel 512. Concentrations are simulated,
volume-weighted upstream samples taken on the preceding quarter
hour, omitting the first 15 minutes. Replacing them by following
samples moved the combined result to 6,376 and 6,303. This
does not quantify true salt load. The two point concentrations
cannot resolve tracer updates, lock flows and vertical differences.

The largest change in inflow volume arose with the turns.
The island supplied the larger change in concentration. Mean
bias at Collinsville stayed positive (+640 to +649) and at
Hunter Cut rose (+772 to +1,084), while the middle reach became
too fresh. National Steel flow error fell in both measured
directions (83.8 to 74.4 and 62.3 to 52.8 m³/s) as the
conductivity error rose (747 to 800 and 611 to 642).

The same reduction in simulated salinity was beneficial in
August and September when Roaring River and National Steel
were too salty. A permanent offset cannot resolve both problems.
Test the responsive pressure control and the exchange with local
storage independently. No side swap or salinity adjustment is
supported. No forecast or operational change.
