# Instrument support and units

## Pier 17

[USGS's water year 2017 instrument description, appendix 1, page 61](https://pubs.usgs.gov/sir/2020/5064/sir20205064.pdf#page=69) locates station 374811122235001 at the northeast corner of Pier 17 and describes a single near-bed conductivity and temperature probe. That year it was 1.2 m above the bottom and approximately 3.7 m below mean lower low water. The pressure record lacked a surveyed reference. The [water year 2015 summary](https://pubs.usgs.gov/of/2017/1022/ofr20171022.pdf#page=2) lists the same mounting height but a different nominal station water depth. These reports cannot certify a current bed elevation or deployment. A point instrument close to the structure can sample a different layer from a numerical cell.

The [YSI 6920 series product information](https://www.ysi.com/6920-v2-2) gives conductivity accuracy on the scale of 0.5 percent of the reading plus 0.001 millisiemens per centimetre. For the sensitivity experiment we perturbed the archived specific conductance by this amount before the existing conversion to salinity. The reported parameter is temperature compensated. This comparison does not cover processing, calibration drift, fouling or other instrument types. No contemporary instrument uncertainty bound has been established.

## Pier 15

The [Exploratorium field station](https://www.exploratorium.edu/environmental-field-station) hosts multiple systems at Piers 15 and 17. We used only the [CeNCOOS SeaBird series](https://erddap.cencoos.org/erddap/info/exploratorium-seabird/index.html) identified in the model settings. Its fixed coordinates match the configured Pier 15 location. Its vertical coordinate is nominally zero. That fact alone does not locate the salinity sensor at the surface or establish that pressure is measured by the same instrument. The SeaBird history references a six-minute source. The actual records here occurred once per hour at 17 minutes past. We retained their UTC clocks.

The [public query](https://erddap.cencoos.org/erddap/tabledap/exploratorium-seabird.csv?time,sea_water_pressure,sea_water_pressure_qc_agg,sea_water_practical_salinity,sea_water_practical_salinity_qc_agg,sea_water_temperature,sea_water_temperature_qc_agg&time%3E=2026-12-01T00:00:00Z&time%3C2026-12-09T00:00:00Z) retrieves only December 1–8 UTC. As specified by the provider, aggregate flags 1, 2, 3, 4 and 9 mean pass, not evaluated, suspect, fail and missing, respectively. Flags apply separately to each parameter. Consult `request.json` for the date and digest of this sample. Public historical archives can be revised.

## Independent pressure checks

[NOAA San Francisco station 9414290](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290) provides the nearest-in-time reference observations used here. Each archived comparison paired a recorded level or air pressure within three minutes of the SeaBird reading. Both instruments cannot be assumed to share the same physical location. The tidal comparison used only variation, independent of a constant vertical datum offset.

[TEOS-10 guidance on pressure and height](https://teos-10.org/pubs/gsw/html/gsw_z_from_p.html) distinguishes sea pressure from absolute pressure. For ordinary near-surface tidal variation at a stationary submerged sensor, the hydrostatic relation gives approximately 1 dbar per metre of water. A mislabeled or unsupported pressure cannot be used to assign salt measurements to a numerical layer. We used the flagged observations only for a source diagnostic and did not convert them to depth. In the atmospheric comparison one kilopascal equals ten hectopascals. This alternative interpretation tests a number scale only. It is not a correction to the public feed.
