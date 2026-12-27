# Red drum, temperature and salt in coastal Louisiana

**The Lake Borgne survey recorded red drum in nine of 1,649 eligible
trawls.** That is too few detections to judge the seasonal model. The
gauge search found good temperature coverage on two rivers, but no
paired practical salinity measurements on the selected channels.
Keep the [fishing rules](../../../regions/mississippi-atchafalaya/fishing.toml)
and live water fields unchanged.

These three studies were registered on December 27, 2026 UTC at
`11c863166e44e9f8962b2b91627f192134bc7b5d`. They check observations and sampling
support. They score no water forecasts, catch forecasts, persistence
or competing models.

## Which fish records can we use?

The [source screen](protocol.md) found historical trawl catches,
including explicit zeroes, with coordinates, date, effort and gear in
the [NOAA Louisiana CAGES record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=corisid%3A6968).
We used the [Gulf observing system's public copy](https://gcoos4.geos.tamu.edu/erddap/tabledap/CAGES_Louisiana.html)
from the Southeast Fisheries Science Center. Its metadata specifies
CC0. The NOAA archive link returned a service error during retrieval.
The [Louisiana sampling description](https://data.noaa.gov/metaview/page?view=xml2text%2Fxml-to-text-ISO&xml=NOAA%2Fcoris%2Fnative%2Fiso%2Fxml%2FCAGES_LA_db_MetadataISO_19115_2.xml)
describes ten-minute tows, species identification and water sampling.
It also flags possible errors in historical temperatures. We did
not use those temperatures to verify a forecast.

The [Louisiana monitoring plan](https://gulfspillrestoration.noaa.gov/media/document/latig2023shellfishmaip1pdf#page=11)
identifies gill nets for larger red drum. That would be a different
survey. The [NOAA fishing effort report](https://www.fisheries.noaa.gov/s3/2024-12/FishingEffortWorkshopReport.pdf#page=7)
describes Louisiana's change to LA Creel in 2014. We did not verify
a comparable public series of individual targeted trips, including
failures, or a matching long gill-net record with zeroes. No angler
success rate can be inferred from these trawls.

## What was measured in Lake Borgne?

Of 125 station records in the public site list, six carried the Lake
Borgne designation. We [registered those six](trawls.md) before looking
at their catches. None met the one-kilometre channel requirement. Even
Bayou Platte was 2.55 km from a model line, and the Rigolets trawl site
was 6.41 km away. This is evidence from the estuary beyond the outlet.
It does not measure red drum in the modeled passes or at Morgan City.

We reduced 86,930 rows to 1,697 sample codes. The gear was a 16-foot
flat otter trawl. We checked the total for species 2060, Sciaenops
ocellatus, against the sign of catch per unit effort. Repeated
species totals in a tow count once. We excluded two tows with
conflicting totals, one with an incomplete or conflicting taxon and
45 with gear notes we could not interpret. Those 45 had no red drum.
Every retained tow had an explicit red drum record, including zero
catches. The survey list could not be checked against an independent
log of all field visits. No absent trip or date was counted as a zero.

| Lake Borgne station | Positive / eligible tows 1986–97 | Positive / eligible tows 1998–2007 |
| --- | ---: | ---: |
| Bienvenue Lagoon | 0 / 3 | 0 / 1 |
| Bayou Platte | No eligible tows | 0 / 1 |
| Bayou Bienvenue | 4 / 396 | 2 / 418 |
| Rigolets | 2 / 383 | 1 / 407 |
| Marques Canal | No eligible tows | 0 / 1 |
| Petie Pass | 0 / 10 | 0 / 29 |
| All six | 6 / 792 | 3 / 857 |

The first period had seven fish over five dates and the second 11
over three. In each period we required 15 positive tows on ten dates.
Both periods covered the fall peak and other months, but neither met
the detection limit. [Counts and exclusions](support.json) include
station totals. **Stop before comparing calendar weights.** Low
capture in this gear does not establish a shortage of fish.

## Can a gauge supply the missing habitat fields?

The [water screen](water.md) checked 57 USGS sites with potentially
relevant series and five NOAA sites. The time-series inventory includes
older or incomplete records. We kept instantaneous temperature and
specific conductance distinct. The query for USGS practical salinity
code 90860 returned no series in the region. Conductance in µS/cm
cannot simply be read as salinity. The selected sensor metadata did
not establish a depth match to the whole water column.

We checked distance to the nearest channel, a straight connection
over mapped water and the name of the waterway. Six invalid polygon
rings among 6,928 shapes prevented a direct union. We excluded those
six shapes from the screen and checked connectivity in the original
geographic coordinates. A conservative mask can reject real water.
For example, [Pilots Station East](https://tidesandcurrents.noaa.gov/stationhome.html?id=8760922)
was 49.5 m away and failed that check. Rigolets at Highway 90 and
New Canal Station also failed the mapped connection. No NOAA site
passed. [Caernarvon Outfall Channel](https://waterdata.usgs.gov/monitoring-location/USGS-295124089542100/)
passed the distance and polygon checks but lies on another waterway.
We excluded its readings. Belle Chasse, Simmesport and Wax Lake at
Calumet had no recent series among these three queried parameters.
These are limits of this [inventory](sites.json) and its screen.

The two gauges below passed. Counts give usable temperature hours
out of 744 in each full month and 600 on December 1–25. Dates are UTC.

| Gauge | Jan 2024 | Jul 2024 | Jan 2025 | Jul 2025 | Dec 2026 | Paired salinity hours |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Baton Rouge](https://waterdata.usgs.gov/monitoring-location/USGS-07374000/) | 744 | 744 | 744 | 393 | 600 | 0 |
| [Morgan City](https://waterdata.usgs.gov/monitoring-location/USGS-07381600/) | 738 | 744 | 743 | 744 | 600 | 0 |

[Hourly coverage and flags](coverage.json) support a separate
temperature test at Morgan City, the downstream gauge. Baton Rouge
supplies river inflow and cannot establish conditions at the mouth.
Neither result fills the missing salt observations.

## Reproduction

Use Python 3.11 or later. The [tests](../../../python/tests/test_red_drum.py)
and `python lake_borgne.py` check the archived [tow totals](tows.json),
coverage rules and decisions offline. Full extraction also requires
Shapely 2.1 or later and pyproj. Each folder needs the named downloads
and fetch.jsonl with a name field and the corresponding saved receipt.
Archive URLs and hashes are in sites.json, coverage.json and tows.json,
respectively. Keep later downloads separate because providers revise data.

```sh
python river_stations.py METADATA
python river_coverage.py RIVER
python lake_borgne.py GULF
```
