# Which channel is being measured?

The [CDEC station descriptions](identity.json) and the [2022 California aerial view](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.651,39.438,-121.595,39.473&bboxSR=4326&imageSR=3857&size=1050,850&format=jpg&f=image) show why the Feather needs more than a single temperature. The outlet joins a narrow river from one side just before it bends and splits around a bar. The low-flow channel approaches from the east. We did not infer depth or a mixing fraction from that picture.

* FRA, at river mile 61.6, is [above the outlet](https://www.waterboards.ca.gov/bay_delta/docs/2023/staff-report/app-a1c.pdf#page=20). The location represents the low-flow water.
* FTA is below Thermalito Afterbay. THA reports total regulated release. Adding the low-flow branch again would count some water twice. A bank thermometer near the junction may not measure the complete cross section.
* FOW, at the [wildlife area boundary](https://www.pcouncil.org/documents/2019/06/agenda-item-g-1-attachment-2-draft-salmon-rebuilding-plan-sacramento-river-fall-chinook-electronic-only.pdf#page=26), and GRL at Gridley measure the river farther down. FOW and FRA are different points. The [June to September low-flow temperature objective](https://water.ca.gov/-/media/DWR-Website/Web-Pages/News/Public-Notices/Files/Final-Pulse-SEIR_ADA-Compliant.pdf#page=184) belongs at FRA.

## What the satellite can and cannot resolve

Contains modified Copernicus Sentinel data 2022. [Use terms](https://dataspace.copernicus.eu/terms-and-conditions) · [Search and scene identifiers](scenes.json) · [Stored pixel metadata](water-check.json) · [Contrast checks](offset.json)

We took two small 10 m green and near-infrared windows and the 20 m scene classification from Sentinel-2 Level 2A. The least cloudy scene covering the sites in each half of the training window was May 24 and July 13 respectively. The table gives distances from the CDEC location to the nearest pixel center with more green than near-infrared signal, rounded to metres. The scene classification offers a second check on those dates. Its original 20 m cells are repeated on the 10 m grid.

| Location | May contrast | July contrast | May scene water | July scene water |
|---|---:|---:|---:|---:|
| FRA | 98 | 98 | 98 | 98 |
| THA | 236 | 231 | 445 | 250 |
| FTA | 60 | 23 | 73 | 13 |
| FOW | 15 | 15 | 60 | 75 |
| GRL | 33 | 33 | 23 | 23 |

The THA coordinate is clearly a poor substitute for a channel center. Even FRA warrants careful georeferencing. Banks, bars, rounding of station coordinates, vegetation, shaded water and pixel resolution can all move these detections. We leave both the coordinates and river geometry unchanged.

## A failed scale interpretation

The first pass applied the advertised scale and offset in each raster band. Median green values in scene-classified water were near 602 and 404 digital counts. Subtracting 1,000 after equivalent scaling made almost all those locations negative in at least one band. Just 1.34% and 1.46% of the usable water-class pixels had both bands nonnegative after the change. The metadata flag for whether the offset had already been applied differed between the scenes. A similar [Earth Search metadata issue](https://github.com/Element84/earth-search/issues/71) is documented elsewhere.

We kept that [failed pass](water-check.json) and separately used the sign of the two-band difference. An equal additive shift cancels in this calculation. The ±0.10 tests in the [new pass](offset.json) use ratios of unshifted counts strictly as sensitivity checks. Neither interpretation establishes a surveyed shoreline.

