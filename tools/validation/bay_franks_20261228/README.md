# What changed at Franks Tract

December 28, 2026. Local research against Sturgeon 2.1.3. The issued forecasts and regional defaults are unchanged.

**The simplest change held up best.** We already use readings from False River and Dutch Slough to estimate how salty their channels are when a run starts. Some of that water has already entered Franks Tract. Carrying the estimated difference into the water still in storage reduced full-run error at Bacon Island on six of six starts and Holland Cut on five of six. It lowered week-two error at both sites every time. The smaller errors still leave room for large misses. Holding the last reading beat the revised model at Bacon Island on five of six starts.

[See every station and lead comparison](matched.md) or [compare the regional gaps](gaps.md). Each error is the root mean square difference from the measured electrical conductivity in µS/cm. Conductivity here is a salt indicator. No percentage of total salt mass can be inferred from it.

![Full and week-two comparisons at the eight withheld stations and three nearby gauges](gauge-comparison.png)

The correction changed 92 wins against holding steady to 94 across 231 supported station and start pairs. Among the eight gauges withheld from the starting corrections it stayed at 23 wins in 48 cases. Counts overlap in place and time. A high win count is compatible with a large absolute error. Port Chicago, for instance, won six of six with a median error of 2,431 µS/cm.

## What the maps and flow records say

![The seven open connections to Franks Tract in the Delta model](connections.png)

The [California Department of Fish and Wildlife](https://wildlife.ca.gov/Conservation/Watersheds/Franks-Tract) describes a salty flood jet from False River and fresher water on the Old River side. The [Bureau of Reclamation](https://www.usbr.gov/mp/nepa/nepa_project_details.php?Project_ID=3460) also describes transport through openings on the east side. These accounts motivated the test. They do not measure the speed or concentration in our six windows.

The map uses archived channel lines, 1,500 regional pool samples from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL and the [DWR Delta 10 m elevation grid](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d). Four model junctions are west of the pool's median easting and three are east. The western share of positive sample depth was 47.6% at +1 m NAVD88 and 46.4% at 0 m. These are fixed spatial weights. We did not infer flooded land from elevation alone or introduce a levee at the dividing line.

All seven connections together were checked over 16,080 five-minute steps on the four original dates. We tracked opening transfers at every internal step. In the control, western inflow averaged 123 to 303 µS/cm above eastern inflow. Shared storage returned a common concentration at each instant. Flow-weighted averages by opening differ because water leaves at different times. We reproduced the original eleven traces exactly. [All opening budgets](audit.json) show simulated concentrations. No field meter inside the tract verified the partition.


## What we would keep

The [portable research function](pool_start.py) operates on one named, fully mixed pool. It needs the starting updates to the channel cells at its seven connections and the prior water history. During each five-minute interval, it estimates the concentration difference in the water entering each opening. It weights the upstream channel-end corrections by incoming discharge and counts any unchanged external inflow in the denominator. It holds the western corrections constant over the preceding 25 hours, a testable assumption. It removes the fraction of the previous difference exported with the water leaving the pool. Only the remaining signed correction is booked in the issue-time inventory. The subsequent solver runs unchanged. Direct pool sources, bank exchanges and ambiguous shared openings are outside this implementation.

The [portable check](native-decisions.json) repeated the six mixed runs with the release solver. The control matched exactly and the 25-hour candidate agreed within 5 × 10⁻¹³ µS/cm. Using the prior 12.5 hours of flows with the same gauge estimates gave the same pass pattern. September Holland Cut error rose from 32.01 to 33.26 with 25 hours. No supported whole-run error rose more than 5%. Day 14 at Bacon improved on all five sufficiently sampled starts. The sixth ended early and had too few measured times. Holland Cut had a small last-day loss on November 19.

**Decision.** Retain the one-pool calculation for independent research checks. These cases were already known when the correction was defined. Test on new starts with the full regional configuration and a stored issue-time observation snapshot before activation. Do not attribute the difference between the two-gauge and western starts to a new feature. The regional configuration already contains the two western channel starts.

## What failed and why

- [Two connected parts](scores-decisions.json) carried separate tracer inventories with unchanged water. Each step transferred the net water needed to maintain the fixed volume shares, using the donor side's concentration. A sensitivity case added equal return flow in both directions equal to the absolute net transfer. A second used the lower level. Both sensitivities and the primary split improved both targets on the initial four starts. Fully remixing each step matched the original control exactly.
- [Additional periods](additional-decisions.json) showed an August loss and October gain. With the existing western branch starts enabled, splitting the pool cut October 3 Bacon error from 162.62 to 132.87 but increased August 19 error from 88.92 to 92.57. [Western-start check](western-decisions.json). Combining the split and stored correction failed its August condition. Adding the correction to the split also worsened September Holland error by 6.0%. [All three decisions](history-decisions.json).
- [August](august.json) was too fresh. The split lowered salt on all six dates. The difference in mean bias accounted for more than the entire August deterioration at both target sites, with fluctuations offsetting part of the loss. The historical concentration run began at zero on August 4 at 08 UTC, only 15 days before that issue. The pool reached about 102 µS/cm at issue. A short spin-up could contribute. Only a separate initialization experiment could establish its size.
- [Bacon Island in September](fronts.json) had positive mean errors in both throughflow directions. We used both channel ends, with three five-minute intervals per matched gauge sample. Northbound accounted for 43.3% and southbound 56.6% of squared error, below the 60% criterion in either direction. No October 3 three-gauge comparison was possible because Highway 4 was missing. The November 2 three-way matches all came after the first week.


## Where to look next

[The station audit](gaps.md) shows Dutch Slough lost all six whole-run comparisons. Block means accounted for 69–96% of squared error using 25 hours. The background accounted for more of the loss against holding across all six starts even when checking 12.5 and 50 hours. Check salt delivery at the western junctions and identify which incoming branch carries the persistent error. The sign changed in August.

Emmaton lost all six week-two comparisons. On four starts, the mean dominated across all three block lengths. On October 18 and November 2 the model's 25-hour means were better than holding steady, but its errors within each block outweighed those gains. Check tidal amplitude and timing separately from the mean there. A block decomposition measures where the error sits. It cannot distinguish tidal phase from every other change within a block.

## Scope and reproduction

All dates are in 2026 UTC. September 3, October 3, November 2 and November 19 were development starts. August 19 and October 18 were additional target periods fixed after the original spatial trial. All six had been inspected before the storage correction. Except November 19 (12 UTC, 332 hours), starts were at 08 UTC for 336 hours on reconstructed and observed forcing. Observations can include later revisions. Assess these as retrospective tests. The data have no DSM2 conductivity forecast paired by issue, site, quantity and target. Sturgeon advances its own expanded water and tracer solution. The warmup and forcing still use archived HYDRO and study inputs.

The two initial stations are Highway 4 and Victoria Canal. West adds the existing DSJ and FAL branch settings, when eligible. DSJ did not pass the August checks. We did not use the other regional starting updates in this paired experiment. Eight evaluation sites were withheld from the initial estimates. The other rows include initialization gauges. Every table retains missing data and reports counts. Read these results as conditional comparisons.

Follow [the rebuild instructions](reproduce.md) for the pinned data and scripts. The [receipts](receipts.json) record the input chain, committed controls and local outputs. The nine dated plans in this folder give the questions and decision criteria. All work remained off the public site.

