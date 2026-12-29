# What the records establish at Upper Jones

## Routine drainage

The district's [April 2016 operations plan, page 14](https://sjmap.org/oesfcm/eops/RD%202039%20Upper%20Jones%20Tract%20EOP.pdf#page=14) describes **one** district drainage station with six individually tested pumps. It identifies the site as Middle River station 0+00. The [levee inventory in the same plan](https://sjmap.org/oesfcm/eops/RD%202039%20Upper%20Jones%20Tract%20EOP.pdf#page=55) places the pump station at 93+40 near the ferry slip. The two descriptions disagree. The inventory also identifies gates controlling Trapper Slough and describes its irrigation use. An outfall on a hydraulic schematic does not establish continuous discharge through the slough.

San Joaquin's [December 2018 municipal review, page 52](https://www.sjgov.org/docs/default-source/local-agency-formation-commission-documents/municipal-services-and-spheres-of-influence/special-districts/reclamation-districts/upper-and-lower-jones-tract---december-2018.pdf#page=52) independently describes seepage collection via internal ditches and a main drainage canal leading to one station. Irrigation gates and the Broadway Canal are separate infrastructure. These documents motivate a shared chemical source test. Neither document verifies operation in a particular quarter hour of 2026.

## The breach in 2004

The [Bureau of Reclamation account](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=2435#page=46) distinguishes the repaired levee from the large flood pump-out that began July 12. [DWR Bulletin 132-05](https://cawaterlibrary.net/wp-content/uploads/2024/09/Bulletin-132-05.pdf#page=29) reports completion on December 18 and distinguishes preliminary work from the operation of ten large pumps. A [July 2004 report reproduced by the pump supplier](https://mwipumps.com/2004/07/13/first-pump-set-near-levee-jones-tract/) describes the temporary installations either side of the railway separating the two tracts. Those emergency pumping arrangements cannot identify the locations or operation of the ordinary agricultural outlets. The [State Water Board record](https://www.waterboards.ca.gov/waterrights/water_issues/programs/applications/transfers_tu_notices/2004/23tuc062404_notice.pdf#page=5) describes a separate salinity response to inundation. A change in ambient Delta water during the breach is not a direct measurement of agricultural drainage.

## Matching historical observations

The DWR station register and field data are the prior study's [station crosswalk](../land_drains/stations.json) and [conductivity observations](../land_drains/measured.csv). The records in this experiment refer only to the Upper Jones subarea. No operation or management of Lower Jones is inferred. Coordinates are latitude and longitude in degrees. Distance here is a short straight-line map estimate using latitude-adjusted longitude. Elevation, the pipe run through the levee and a historical change of location could affect it.

| DWR sampling station | Published coordinate | Nearest represented outlet | Other outlet | Observation support |
| --- | --- | --- | --- | --- |
| B9V75441298 · UPJONESPP01 | 37.90580, −121.49830 | 115 at 258 m | 121 at 4,903 m | One day in March 1987 |
| B9V75641318 · UPJONESPP02 | 37.93910, −121.53160 | 121 at 187 m | 115 at 4,965 m | 59 days from March 1987 through July 1994 |

The hydraulic extract puts node 115 at the meeting of channels 136 and 137 and node 121 where 143, 144, 145 and 258 meet. The previous [network route audit](../bay_drain_history_20261229/geography.json) puts the receiving Middle River sample on channel 144, about 253 m by channel from 121 and 6.37 km from 115. The historical plant coordinates and the channel sample measure different waters. No direct, dated contemporary pump returns or paired pump chemistry were available in this record. The two associated area shares in the input are compatible with the same total island area. They do not prove that either record is still a separate active outfall.

The only same-day pair, March 30, 1987, measured 1,010 µS/cm at the first location and 507 at the second. Current seasonal model inputs can have the opposite contrast. The second station has 60 samples across 59 days, with daily medians spanning 453 to 1,120 µS/cm. The median of the daily values is 750. Weighting years equally gives 731. Neither statistic is a modern seasonal standard.

## Aerial evidence

Both retrieved frames use the 2022 USDA National Agriculture Imagery Program mosaic served by the California Department of Fish and Wildlife. Each covers 720 m by 720 m with the pump coordinate at the center, north up, EPSG 26910. Use the exact [requests, extents and image digests](aerial.json) to check whether a later service response matches. The frames are not redistributed.

At [the first historical location](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=631657,4196066,632377,4196786&bboxSR=26910&imageSR=26910&size=760,760&format=jpg&f=image), agricultural tracks meet the levee near a small field ditch. Water follows a bend and a channel joins from the west farther south. A different tone across the scene is an imagery seam. The frame does not resolve a working outfall or a transfer through the levee. It would be unwarranted to remove or disable this port because a pipe was not obvious.

At [the second historical location](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=628672,4199715,629392,4200435&bboxSR=26910&imageSR=26910&size=760,760&format=jpg&f=image), two drainage channels from the east appear to approach the levee on opposite sides of a linear crossing. The river branches to the west. The recorded pump location is by a bend in the levee road south of the crossing, beside the southern drainage feature. Linear structures and facilities are visible, but their precise function, pumping direction and discharge are unresolved. The two scenes are consistent with different nearby waterways. Neither resolves the exact hydraulic attachment or confirms simultaneous discharge.

An initial image reader dependency was unavailable. The first [geographic-coordinate request](aerial-attempt.json) also failed the image acceptance check. The repeat in the dataset's projected coordinates produced two validated JPEG frames. The camera date is limited to the mosaic year. This evidence does not show flood dewatering in 2004 or operating conditions in 2026.
