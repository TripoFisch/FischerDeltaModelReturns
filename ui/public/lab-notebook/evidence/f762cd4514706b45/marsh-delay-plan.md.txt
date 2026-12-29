# Can a tide spreading over a restored marsh change its arrival at the gates?

Registered on 29 December 2026 UTC before the indicated numerical trials.
Use the six historical development starts from the Bay hybrid research
archive, Sturgeon v2.1.3 with its guarded salt restart and unchanged eight
excluded sites. The 2026 archives begin on August 19, September 3, October 3
and 18 and November 2 at 08 UTC for 336 hours and November 19 at 12 UTC for
332 hours. Preserve observed boundary reconstructions and all external inputs
except the stated gate changes. No independent holdout. Leave the protected
reserve sealed. No production changes. Compare against the previous margin
control at identical observed times. These replays cannot establish skill on
a live 14-day forecast.

All gate settings, water-level and inflow boundaries use the unmodified
reference here. The control includes archive discrepancies in gate
operation. Begin with October 3 when the operating mode agrees with the
ledger throughout the run. Test the registered alternatives on August
19 and November 2 as well, the two summer/winter tidal-mode checks.
These dates are diagnostic development evidence. Verify against the
current verified UTC gauge rules. Keep every measured concentration and
the existing gate-side sample unchanged for the broad comparisons.

- [CDFW permit 2081-2020-062-03, pages 2–4](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=193439#page=2) describes five exterior openings at Bradmoor with widths of 130–230 feet and inverts near 0 to −1 foot NAVD88. It also documents ditch fills and interior openings. The early text gives a 607-acre project extent.
- [The 2021 DWR monitoring plan, pages 9–11](https://www.ecoatlas.org/upfiles/6548/Bradmoor%20and%20Arnold%20Monitoring%20Plan_AMMP_BradArnold_January2021.pdf#page=9) puts Nurse Slough west of Bradmoor, Denverton Slough north and east, and Little Honker Bay to the south. Its restoration description gives 470 acres and five exterior openings. Use that smaller area as the cap for active ground. Do not assume either acreage is always flooded. The design figure could not be recovered at usable resolution for this work.
- [The Suisun Resource Conservation District, April 2025, page 5](https://suisunrcd.org/wp-content/uploads/Newsletters/2025_Newsletters/april25final.pdf#page=5) reports five cuts completed in 2022.
- [2022 California NAIP](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.941,38.168,-121.893,38.206&bboxSR=4326&imageSR=3857&size=895,901&format=jpg&f=image) locates the perimeter, upland hill and adjacent rivers. The image may predate the completed work. It cannot establish the precise as-built positions, modern invert levels or sediment accumulation. The [wider photograph](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.054,38.104,-121.865,38.208&bboxSR=4326&imageSR=3857&size=1130,810&format=jpg&f=image) shows the channel's route through the marsh. Neither image measures salinity, water depth, current or groundwater seepage.

## Three independent physical changes and a placement sensitivity

1. **Sections.** Update only the Manning momentum coefficients of the
   seven surveyed marsh reaches that pass the registered geometric
   consistency test. Keep the original cross-sectional volumes for both
   the water and the tracer. Scale n by the square root of the ratio
   of reach-mean bed-following geometric resistance to the virtual-table
   resistance at +1 m. Apply it only with consistent direction across
   +0.5, +1 and +1.5 m and the full, central and one-cut-excluded means
   at all levels. Keep the table where the response changes sign.
2. **Bend loss.** An independent momentum hypothesis. Estimate the turning
   vector change over successive one-width pieces of the mapped slough.
   Remove the open-water segment of 511 using the registered terrain
   survey. Ignore end fragments less than one width and average the
   contributions on centerline sections smoothed over one width. Treat
   the share of velocity perpendicular to the next reach as dissipated
   in that turn. The hypothesized energy loss is sin²(angle) × v²/(2g)
   summed along the path. Translate that extra loss into equivalent
   Manning resistance over the reach at +1 m with its model hydraulic
   radius. This is a high-side momentum test. Real secondary currents
   may return some energy. Do not fit a coefficient to the observations.
3. **Bradmoor.** Add the 393 connected 60 m ground cells registered in
   the island survey as a native two-dimensional flooded block. Use the
   same prior roughness (0.035) as the other regional flooded blocks,
   explicitly an assumption. Couple to the underlying nodes through five
   boundary faces. Set each cut and its first cell to 0 m NAVD88, the
   higher permitted invert. The rest of the internal bed stays untouched.
   Keep the five parent nodes, chosen faces, and all routing values in
   bradmoor-grid.json's rim arrangement. Include the block from hydraulic
   warmup onward. Initialize any wet area from its bank concentrations,
   preserve startup ground mass separately, and carry its salt and water.
4. **North.** Repeat with the registered alternate footprint of five
   openings. Change the faces and node assignment only. Both patterns
   are scenarios bounded by the permit. Coarse channel nodes and uncertain
   present elevations preclude operational use.

## Pass and stop

For each run require the unchanged prescribed boundary stage, nonnegative
water, valid concentrations in channel and island, successful transfer,
tracer residual <1 ppm and whole restored-island water continuity error
below 1 ppm of gross passage after accounting for storage at every five
minutes. Retain failed trials if a remaining budget or solver check fails.
A numerical crash may be isolated with the same input and a smaller
diagnostic domain. Never score an incomplete trajectory. If a two-dimensional
trial exceeds the compute lane's memory or time, report the limitation
and attempt a conservative lower-cost variant under a new plan.

Evaluate measured National Steel flow and the CSE-to-MSL and CSE-to-NSL
phase differences. Compare MSL at both gate faces and score the marsh side
as the physical pressure test. Report absolute head and de-meaned stage
errors, paired flow, local salt and regional concentration, with every
sample on the same station clock and original station locations. Require
lower mean absolute relative phase error over the two pressure differences
and a reduction in National Steel discharge RMSE. A physical improvement
with worse local salt must still show the loss. To extend to the final
three dates require the pressure and discharge improvements both on at
least two of three starts and in the mean. For extended runs apply every
broad salinity, flow and matched DSM2 rule in the gate study too. Keep
the six-start original controls. Do not replace untested dates with a
zero-effect result. A small pressure improvement is a reason to continue
checking the mechanism, never a reason to promote without salt evidence.
