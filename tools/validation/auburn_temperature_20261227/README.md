# Where do we have water temperatures we can use?

**We have readings for 31 of 32 requested stations. Only the Bay–Delta
has river reaches configured to carry heat downstream.** A missing
temperature in a fishing report can reflect the model's limits even
when the thermometer works. A gauge in a tributary does not measure
the open estuary. We made no operational changes and did not estimate
catch or score a forecast in these four studies.

We registered each question before checking it on 27 December 2026
UTC at `54dbb2bdb3759c959bc4f57ace7514b3f1c16b03`. The station,
catchment, forecast timing and regional checks use different records.
The last section lists the files needed to repeat them.

## Is there a thermometer at Auburn?

The [regional configuration](../../../regions/puget-sound/region.toml)
requests flow and temperature at the [Green River near Auburn](https://waterdata.usgs.gov/monitoring-location/USGS-12113000).
The site is on the model line at 46.98 km. USGS lists eight series
for stage, discharge, turbidity and surface velocity. None measures
water temperature. USGS returned no temperature observations for the
third quarters of 2015 and 2023 or October 1 through December 25,
2026. We stopped there under the [source plan](protocol.md).
The Green River had no temperature field in the 05:45 UTC publication.
The [NOAA AUBW1 forecast](https://api.water.noaa.gov/nwps/v1/gauges/AUBW1/stageflow/forecast)
contained discharge and stage. A temperature comparison there is N/A.

## Where else could we check the river?

The [alternate search](alternate.md) screened 83 USGS temperature
series. Thirty-nine were instantaneous. Only one combined a suitable
location with the required history and recent readings. The [Tukwila
golf course station](https://waterdata.usgs.gov/nwis/uv?legacy=1&site_no=12113390)
is on the tidal Duwamish below the Black River, 35 m from the model's
upper Duwamish line. The station metadata leave the immersion depth
uncertain. Another gauge on this reach, 12113415, was within 3 m of
the line but its temperature series covered only 2015–19.

| UTC sample | Exact hourly readings | Possible hours |
| --- | ---: | ---: |
| January 2025 | 717 | 744 |
| July 2025 | 741 | 744 |
| July 2026 | 720 | 744 |
| December 1–25, 2026 | 600 | 600 |

The [state monitoring review](https://apps.ecology.wa.gov/publications/documents/2510064.pdf#page=53),
[King County station map](https://green2.kingcounty.gov/hydrology/gaugemap.aspx)
and [earlier Green River study](https://your.kingcounty.gov/dnrp/library/archive-documents/wlr/watersheds/green/pdf/GD_WQA_Temp.pdf#page=19)
describe other sampling. We could not establish a comparable continuous
2015–26 record with consistent methods, flags and forecast-time versions
from them. Other local instruments may exist. Keep Tukwila separate
from Auburn and from the Tacoma marine thermometer.

## Could these readings have started a forecast?

[Timing test](tukwila.md) for Tukwila from January 1, 2015 through
December 25, 2026. All four overlapping extracts matched down to
the timestamps of the last changes. We retained 99,496 hourly values
including 2,876 provisional readings. We excluded 4,177 flagged hours
and 316,414 observations between clock hours. Source change times
were rounded up to the next whole second when fractional.

Of 35 scheduled historical starts, **31 had the following 14 days of
observations. Only nine also had the required input history.** We
excluded versions changed after the start. At both two and six hours
of assumed reporting delay, 11 starts had adequate recent temperatures
and 11 supported a 24-hour change. Nine met all the tests together.
These are September 1, 8 and 15, October 1, November 1, 8 and 15,
and December 1 and 8. The other starts do not prove that the gauge
was offline. Its original values could have been replaced.

Eight of eleven training years met 80% coverage by January 1, 2026.
Only 5,930 of 8,784 hours in 2016 qualified. All 8,611 usable 2025
hours carried later revisions. That ruled out the preselected seven
training years. The quarterly counts of complete starts were 0, 0,
3 and 6. Only 9 of the 25 [archived weather starts](../morgan_heat_20261227/weather.md)
could be matched, below the required 18. We stopped before extracting
any local air temperatures or fitting a forecast. A source timestamp
cannot tell us when the observation actually reached the model.

NOAA comparison **N/A**. The closest of the 320 stations in each of
the [August](https://noaa-nos-ofs-pds.s3.amazonaws.com/sscofs/netcdf/2026/08/01/sscofs.t03z.20260801.stations.forecast.nc)
and [December](https://noaa-nos-ofs-pds.s3.amazonaws.com/sscofs/netcdf/2026/12/01/sscofs.t03z.20261201.stations.forecast.nc)
03 UTC SSCOFS forecast files was 11.51 km away. No site passed the
500 m test. This leaves gridded products and other models untested.

## Which measurements get through across the nine regions?

The [regional plan](requested.md) counted explicit water-temperature
requests in the nine `region.toml` station lists. Releases use some
of those same stations. Automatic inputs, overlays in separate
files and public gauges outside the lists are outside this count.
The final column uses the [December 27 field inventory](../field_outlook_20261227/README.md)
from 05:15–06:45 UTC. It records field presence for one set of
published issues. We exclude the older canal temperature from the
Sturgeon Delta. A number in the last column does not establish accuracy.

| Region | Passing / requested | River releases | Temperature in Sturgeon |
| --- | ---: | ---: | --- |
| San Francisco Bay–Delta | 25/25 | 7 | Seven rivers, Bay and coast. Missing in the internal Delta. |
| Columbia | 3/3 | 0 | Missing |
| New York Harbor | 1/1 | 0 | Missing |
| Puget Sound | 0/1 | 0 | Missing |
| Rhine–Meuse | 2/2 | 0 | Sea only |
| Bosporus | No explicit request | 0 | Missing |
| Humboldt Bay | No explicit request | 0 | Missing |
| Mississippi–Atchafalaya | No explicit request | 0 | Missing |
| Venice Lagoon | No explicit request | 0 | Missing |

We required at least 480 of 600 exact UTC hours from December 1–25.
For USGS we counted hours present both in the current agency files and
in a read-only snapshot of the station store. We checked units,
coordinates, series and flags independently of the model. The
[USGS reader](../../../python/fdmr_adapters/usgs.py) selects the
unlabelled sensor if several report. At Freeport we used the right
bank pump stand and kept the East Fender measurements separate.
The 16 reporting USGS sites had intervals of 15, 30 or 60 minutes.
At Portland on the Willamette, 599 agency hours and 567 stored hours
overlapped on 566. The archive now has 33 hours missing locally and
the store has one absent from the current source. These counts cannot
tell when the agency supplied each value or whether readings agreed.

For California's [CDEC](../../../python/fdmr_adapters/cdec.py) and
Dutch [Rijkswaterstaat](../../../python/fdmr_adapters/rws.py)
sites we verified stored observations only. All 13 California stations
had 597–600 unflagged hours apiece from the adapter for sensor 25.
The Dutch stations had 599 and 600 hours respectively, with code 00
and unchecked status. Lobith has no depth filter. Hoek van Holland
requests −250 cm. Stored SI units and accepted flags do not establish
instrument depth, calibration, source revision dates or independent
agency confirmation. We applied the [runner's](../../../python/fdmr_runner/fetch.py)
quality conventions and report only stored support for these two sources.

The [river calculation](../../../python/fdmr_runner/publish.py) needs
a measured upstream release and weather zones. The seven California
releases use KWK, 11446500, FTA, NGQ, 11273400, 11289650 and
11302000. The Bay–Delta specifies eight weather zones. The other
regions lack those paired river settings. The Bronx River is a
different water body from the harbor. Johnson Creek and the
Willamette at Portland cannot stand in for the Columbia at Bonneville.
A local temperature forecast needs appropriate upstream boundaries,
travel time and independent thermometer checks before use. Tidal
habitat also needs a thermal field in its own water.

## Reproduction

Use Python 3.11 or later, repository dependencies, h5py and NumPy.
Run in this directory with the repository's `python` directory on
`PYTHONPATH`. The [offline tests](../../../python/tests/test_auburn_temperature.py)
repeat the timing and regional counts from the archived files.

```text
python auburn_source.py AUBURN RIVER
python other_gauges.py LOCAL
python tukwila_clock.py QUARTERS LOCAL NOAA
python regional.py REGIONAL
```

The directories contain the original files under their receipt keys,
with a `fetch.jsonl` manifest of file name, URL, retrieval time,
modification header and SHA-256. NOAA uses `netcdf.jsonl`. The river
forecast input is the AUBW1 response. For the original NOAA manifest
see the [marine check](../sound_heat_20261227/inventory.json).
The regional script uses [the stored counts](counts.json).
`python station_counts.py PATH_TO_STORE` prints the read-only snapshot
for an authorized local database. It selects only the 32 named
temperature series during the study window. Preserve the existing
receipt. A later database or agency response may differ. A fresh
capture cannot reconstruct overwritten versions.
