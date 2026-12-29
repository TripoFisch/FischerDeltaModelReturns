# Where the Tom Paine reading comes from

## Instrument, identifiers and uncertainty

The [state station registry](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=TPP)
and the [DWR conductivity list, page 2](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/Available-Data/MSS_ECDataTableLinks_20240626-KT_ADA.pdf)
agree on the location of TPP, 37.767284° N, 121.351028° W. DWR identifies
station B95425, a YSI EXO sonde, and a start on 13 January 2022.
The registry calls this event sensor 100. The matched data are quarter-hour
samples. The [sampling work plan](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Plan/Attachment-2---Point-Source-and-Ion-Sampling-Work-Plan.pdf)
places the instrument on a north-bank pump platform (PDF p. 57). Its
instrument specification of ±0.5% of reading (p. 38) does not establish
error bars for a particular station in the field. The immersion depth,
local draw-off, fouling, calibration at each visit and cross-section
representativeness on these days remain unknown.

The earlier stage entry for Pescadero pump 6, same code (work plan p. 12),
is 12.6 m away. The [telemetry catalog](https://mesonet.agron.iastate.edu/sites/networks.php?network=CA_DCP&station=APC)
lists TPPC1 91.0 m east of the monitored position on the far side of the
road. The state registry records a coordinate update on 23 July 2014.
Do not relocate the sonde to that telemetry point. There is no evidence
of another active conductivity instrument there.

## Two independent image sources

- [2022 USDA NAIP aerial detail](tp-map-head.png) via the California
  Department of Fish and Wildlife. The state coordinates project to
  pixel (507, 418), origin upper left, virtually on the visible structure
  at the covered east end of a narrow slough. The apparent agreement of
  one exported pixel is not survey accuracy. The approximate local
  bank span from the image is 31 m. Dark open-looking water is visible
  about 39 m west of the platform. Color does not identify the bed or
  any vegetation species.
- [2022 USDA NAIP context](tp-map-bend.png) and
  [22 July 2024 Sentinel-2 context](tp-map-sentinel.png). The latter
  contains modified Copernicus Sentinel data (2024), a 10 m true-color
  subset of scene S2A_10SFG_20240722_0_L2A. Both show the larger bend.
  The satellite image alone cannot locate the sensor, test whether the
  channel passes below roads, or show direction or mixing. The catalog
  flags the offset as applied but also reports −0.1 in the raster
  attributes. The [provider documents the metadata issue](https://github.com/Element84/earth-search/issues/9).
  The calculation reports both conventions. No index threshold, depth
  estimate or wet area enters the station decision.

## Which numerical support?

The [DWR historical grid](https://data.cnra.ca.gov/dataset/ee79557d-1280-488b-9408-80e634119423/resource/fdcd15c6-693b-4feb-92e3-e4c481ae87f3/download/dsm2_grid_2026-04-16_historical_shapefiles.zip)
places the instrument alongside channel 185. This file's name is a
publication identifier. Survey dates for the individual segments are
unverified. All 14 hand-marked context points are within 13 m of the
source axis. The next distinct reach is more than 900 m from the station.
The first cell goes from the node at the head to 196.6 m down the
channel. The state location projects 19.77 m longitudinally and 11.62 m
laterally from the 38-point source axis in NAD83 UTM 10N. Adding the
schematic upstream connector changes the longitudinal estimate to
25.52 m. Using the deployed map line gives 18.91 m. The alternate
stage coordinate gives 27.37 m on the source axis. Even a 50 m error
circle projects within the same cell, 0–69.8 m. These offsets test
sensitivity and are not calibrated uncertainty intervals.

Channel 185 joins 186 at node 152. Node 151 has an external source
and represented diversion and seepage. The named Tom Paine pipes
are elsewhere on channel 194 at node 149, according to the
[operation record](tp-switch-inputs.json). The imagery provides no
basis for moving the station to the pipes, adding another conduit
or changing the diversion. Land cover near a bank can be evidence
for investigating subcell exchange but cannot determine a rate.

The reported station currently samples 177 ft or 53.95 m along
the reach. Linear interpolation from the end node to the first
cell's center gives that node 45.12% weight. Projecting the station
to 19.77 m raises this to 79.89%. A sonde in the slough may see
resident cell water instead. Test those hypotheses on identical
histories with the present station retained as control. There was
no inspection of measured conductivity in choosing this support.
