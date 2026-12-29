# Which water did the Delta instruments sample?

This source register distinguishes station coordinates, bed survey locations and instrument mounting. It covers the six 2026 replays. The public records support a depth test at Emmaton and Rio Vista Bridge. They do not identify which mount was in the water on a particular replay date.

## Two defensible depth tests

The [Environmental Monitoring Program's water year 2025 methods and Tables 1–2](https://www.empdata.org/cwq/cwq-report.html) assign D22 to Reclamation and D24A to DWR. Both programs measured specific conductance at 25 °C. The report describes two mount types.

| Mount | Elevation to sample, positive upward | What changes with the tide |
|---|---|---|
| Float | Local water surface at the sample time minus 1 m | The instrument follows the surface. |
| Fixed cable | Local mean low water minus 1 m | The instrument stays at one elevation. Its depth below the surface varies. |

Mean low water needs a local tidal reference in the same vertical datum as the water level and bed. A zero on the NAVD88 elevation scale cannot supply that reference. If only antecedent modeled low tides are available, label their mean a proxy and freeze it before issue. Reject dry, buried or out-of-water sample positions. A model with one depth-averaged concentration cannot distinguish the two mounts. A two-layer model can also put both in the same layer. Report how often the alternatives actually sample different layers.

Use both mounts across the plausible horizontal positions, with no refitting or selection on observed conductivity. Compare the bank column, full section and each mount on common wet timestamps. Record the sign and range of the change in error, missing support and any persistent disagreement between flood and ebb. This separates uncertainty about what the instrument saw from changes in the amount of salt transported. Confirm the mount and dates from maintenance records before replacing an operational sampling point.

## Horizontal records

Coordinates are latitude and signed longitude in degrees. [California's October 29, 2026 monitoring plan, Appendix A, page A-6](https://waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/docs/2026/2026-fnl-bdplan-app-a.pdf#page=7) separates continuous and discrete locations. Its [coordinate note](https://waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/docs/2026/2026-fnl-bdplan-app-a.pdf#page=12) specifies NAD83 at 1:24,000 map scale. The plan cannot establish where equipment sat during an earlier deployment.

| Record | Evidence to use for a position check | Limit |
|---|---|---|
| Emmaton, EMM | Appendix A assigns D22 continuous recording to 38.08406, −121.73912. The [2024 Sacramento River inventory, Table 5-4](https://cawaterlibrary.net/wp-content/uploads/2024/06/BCR_Main-Report_Sections-1-8_March-9_2024.pdf#page=253) lists the former CDEC water quality coordinate 38.084272, −121.738924. | D22 also has a separate discrete point at 38.08453, −121.73914. D22A referred to Sherman Island in earlier reports. |
| Rio Vista Bridge, RVB | [DWR Table 20](https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Endangered-Species-Protection/SFHA-Synthesis-Report-Final-Version.pdf#page=138) lists 38.159737, −121.686355. The [2022 CEMP station crosswalk](https://www.waterboards.ca.gov/waterrights/water_issues/programs/drought/tucp/docs/2022/20221101_cond9_usbr.pdf#page=196) pairs RVB with D24A at 38.16016, −121.6853. Appendix A pairs RVB with D24 at 38.15891, −121.68721 for continuous multiparameter sampling. | Preserve the program and year. The SRV discharge location and RVB conductivity location are distinct. |
| Bacon Island, OBI | Appendix A lists the D28A continuous point at 37.96980, −121.57210. [Reclamation Table 1](https://www.usbr.gov/mp/bdo/flow-wq-monitoring.html) lists OBI at 37.97, −121.571. | The D28A discrete point at 37.97038, −121.57271 has a different use. No direct evidence establishes the 2026 probe depth. |
| Middle River, MDM | Reclamation lists 37.94278, −121.533. [Appendix A, HAB5](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/docs/2026/2026-fnl-bdplan-app-a.pdf#page=11) lists a multiparameter location at 37.9427017, −121.5341175. | HAB5 lacks an explicit MDM alias in that table. Keep it as a separate location hypothesis. |
| Victoria Canal, VCU | [Appendix A, HAB3](https://waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/docs/2026/2026-fnl-bdplan-app-a.pdf#page=10) gives 37.8717, −121.5283. Reclamation lists VCU at 37.87083, −121.530. | The former matches the model pin. The latter appears in a flow and sediment program. Neither confirms the conductivity inlet. |
| Threemile Slough, TSL | Reclamation lists 38.10333, −121.686. The [2022 agency crosswalk, Table 3](https://www.waterboards.ca.gov/waterrights/water_issues/programs/drought/tucp/docs/2022/20221101_cond9_usbr.pdf#page=24) links TSL to USGS 11337080 and identifies DWR as a core water quality partner. | Reclamation's June 2026 inventory lists sediment at TSL. A station identifier can span programs and instruments. |

## Two checks on interpretation

The [historical USGS Middle River sediment archive, page 1](https://nrtwq.usgs.gov/pdfs/11312676/pdfs/p99409_0.pdf#page=1) describes a channel averaging about 16 ft deep and reaching about 28 ft in the deepest part. These are channel depths. The archive labels 37°56′34″ N, 121°31′59″ W as NAD27. The 2022 agency table labels the same figures NAD83. Flag this conflict before combining coordinates. The [USGS bed survey](https://pubs.usgs.gov/ds/1026/ds1026.pdf#page=27) also gives independent Threemile water depths of 7.2, 6.8 and 8.5 m at the left, center and right sampling points on May 26, 2011. These samples were taken at different times. They provide no fixed bed elevations or sonde depths.

The [February 2026 Reclamation network update](https://www.usbr.gov/mp/bdo/docs/continuous-flow-wqmn-update260227.pdf) dates its handover from USGS to November 18 through December 12, 2025. Delayed telemetry, manually collected data and temporary instruments complicate comparisons across the transition. The [June 2026 station status report](https://www.usbr.gov/mp/bdo/docs/station-status-handout20260612_508.pdf) lists expanded water quality on CDEC at MDM and OBI and identifies two sondes at Mallard Island, MIT and MIB. The project uses MAL. Confirm instrument identity and paired timestamps before using those two records as a depth check. A missing USGS series alone cannot establish an outage. Two feeds can also redistribute one instrument's measurements.
