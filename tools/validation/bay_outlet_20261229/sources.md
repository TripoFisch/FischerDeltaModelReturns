# Which flow does a daily label describe?

A calendar date on a retrospective account does not establish when that estimate reached a forecaster. The code under test reads CDEC station DTO sensor 23 at the daily interval. [The adapter](../../../python/fdmr_adapters/cdec.py) interprets an observation labelled 00:00 using UTC−8 throughout the year. [The Bay extension](../../../python/fdmr_runner/bay.py) can place a recorded daily value beginning at that timestamp. That is a plausible alignment for representing the day in hindsight. It cannot establish that the completed observation was available at the first instant of the same day. All public measurements in these experiments remain unchanged.

## Computed estimates

- The [CDEC requests](dto-requests.json) return the station code DTO, sensor number 23, the type OUTFLOW and cubic feet per second. Every response used the same date and observation-date label. These data alone do not establish the operational latency. A [2012 EPA workshop note](https://19january2021snapshot.epa.gov/sites/static/files/documents/notes-on-estimating-x2-with-dayflow.pdf#page=5) records DWR staff describing the computation as an inflow and withdrawal balance. It does not guarantee unchanged processing today.
- The [California Department of Water Resources](https://water.ca.gov/Programs/Integrated-Science-and-Engineering/Compliance-Monitoring-And-Assessment/Dayflow-Data) describes Dayflow as an annual calculation of daily water accounts. Its outflow estimate omits tidal exchange, fortnightly estuary storage and atmospheric pressure. Earlier [water-balance checks](../bay_shoal_20261229/water.md) show the scale and signs of the component flows. The data may have been updated well after the date shown. These two estimates share inputs and are not independent confirmation of each other.

## A signed four-channel observation proxy

The [February 2022 report hosted by the California Water Boards](https://www.waterboards.ca.gov/drought/tucp/docs/2021/20220201_report_cond7.pdf#page=48) identifies four specific USGS stations for a tidally averaged outflow calculation. This resolves the ambiguity between station aliases and similar names at nearby positions. The [USGS field network](https://www.usgs.gov/news/usgs-science-work-san-francisco-bay-estuary) and [USGS fact sheet](https://pubs.usgs.gov/fs/2015/3061/fs20153061.pdf#page=4) describe the network and additive construction. Keep the source signs. In particular, [the documented positive Threemile direction](https://doi.org/10.1029/2004WR003753) is from the San Joaquin towards the Sacramento.

| Station | Identity used here |
| --- | --- |
| Sacramento River at Rio Vista | [11455420](https://waterdata.usgs.gov/monitoring-location/USGS-11455420/) |
| Threemile Slough near Rio Vista | [11337080](https://waterdata.usgs.gov/monitoring-location/USGS-11337080/) |
| San Joaquin River at Jersey Point | [11337190](https://waterdata.usgs.gov/monitoring-location/USGS-11337190/) |
| Dutch Slough below Jersey Island Road | [11313433](https://waterdata.usgs.gov/monitoring-location/USGS-11313433/) |

These are direct discharge series acquired for the [earlier reach experiment](../bay_reaches_20261229/discharge-archive-2024.json). The gauges measure velocity and infer section discharge. A tidal model can disagree with this proxy because of storage, clock alignment, changing cross sections, observational uncertainty or missing forcing. An individual discrepancy cannot show which instrument or model is wrong.

An ordinary 24-hour average can alias the lunar tide. [USGS describes how tidal filtering addresses this problem](https://pubs.usgs.gov/sir/2017/5050/sir20175050.pdf#page=33). Here three successive moving means use 96, 96 and 100 quarter-hour samples. The equivalent kernel has 290 samples, with a centre at 144.5 intervals. The first filtered value within a reporting day corresponds to 00:07:30. The last corresponds to 23:52:30. Its last input lies 36 hours after that reporting day ends. A fully centred daily target has no place in an issue-time predictor before that last measurement. This is a reconstructed low-pass indicator and cannot be called the published USGS net Delta outflow series.
