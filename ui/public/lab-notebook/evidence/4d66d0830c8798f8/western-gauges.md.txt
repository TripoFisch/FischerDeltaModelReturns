# Additional gauges on the western marsh

The [published station schedule](https://waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/docs/2026/2026-fnl-bdplan-app-a.pdf#page=8)
and CDEC instrument cards identify the same site by different levels of
geographic precision. See [west-gauge-map.json](west-gauge-map.json) for
both positions, the closest three aligned reaches and source URLs.
The aerial imagery comes from California Fish and Wildlife's 2022 NAIP service.

[SNC](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.090,38.179,-122.075,38.191&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image) · [CYG](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.098,38.147,-122.082,38.160&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image) · [GYS](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.101,38.113,-122.086,38.125&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image) · [VOL](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.057,38.175,-122.039,38.187&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image) · [ROR](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.893,38.089,-121.882,38.098&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image)

## What the photos show

- At SNC the imagery shows narrow channels following property boundaries,
  with a straight section beside a crossing and ponds behind an embankment.
  The board's position and the instrument card project 27 m apart along 476.
- CYG lies on a slough that crosses a road and curves southward. The
  positions project 43 m apart along 474 and the surrounding junctions
  are farther away.
- VOL is at a broad river bend near the mouth of a second, narrower slough.
  The two published positions disagree by 265 m. One projects 181 m
  off the nearest channel. Access to water at both coordinates would
  not establish the same measurement point.
- GYS is by a narrow bend with a network of interior marsh channels.
  The two coordinates choose different modeled reaches at a junction.
- ROR is beside the Roaring River intake opposite the main gate. The
  image shows a separate path leaving the slough. Model reach 529 has an
  intake control at node 418. Treating ROR as measuring common water on
  either face of the radial gates is unsupported.

The imagery does not identify a submerged intake, exact vertical sample
position, flow direction or the quality of current observations. Use
the station schedule as the primary sample distance, with the CDEC
coordinate as a second fixed sensitivity. The hydraulic coordinate
follows the network's increasing distance, which need not be the
instantaneous flow direction.

## Method and independence

Run `python -Bu site_cards.py` in isolated public retrieval scratch.
Run `python -Bu west_geometry.py` offline after the original inputs
and station tables are available. The geometry helper from the
[tidal-reach study](../bay_tidal_reach_20261228/flow_truth.py) checks the
archive digest and orders each mapped line from its starting node.
The field projection fraction scales to the designated model length.
The eligibility test uses half the assigned channel width plus 50 m,
both coordinate sources, site and bank identity, operating history
and a check on direct gate and hydraulic boundary assignment.

Neither accepted site occurs on the 43-site historical table or in
the corresponding position flags. The guarded restart works on those
historical observations. The accepted channel endpoints are outside the
open hydraulic boundaries. This is evidence of observation separation
for a supplemental test. It does not rule out indirect effects of the
same area on historical boundary reconstruction, agency calibration
or adjacent sites. The dates remain the same previously studied
development dates.
