# Puget Sound water temperatures and the location of tide gauges

**Tacoma was the only one of six gauges with enough measurements for
this temperature test.** On the same forecast hours a simple local
estimate came closer than NOAA's forecast interpolated to one assumed
depth. Holding the last reading was even closer in December. No
operational Sturgeon temperature forecast was issued here. The test
cannot establish how well we predict fish movement.

These five studies were registered on December 27, 2026 UTC on
`e769a47a8c9d7c9760d98f2b88f7ff90ee4ef1dd`. All water estimates here use one
Tacoma thermometer. The [separate Seattle fish study](../ballard_passage_20261227/README.md)
uses real sockeye passage counts at the locks.

## Where did we find usable thermometers?

The [source plan](protocol.md) checked [NOAA CO-OPS](https://tidesandcurrents.noaa.gov/inventory.html?id=9446484).
Counts below give exact UTC hours with unflagged measurements. An
August has 744 hours. December 1–25 has 600. Zero means no qualifying
values from either the hourly or six-minute product.
The [inventory](inventory.json) includes metadata and retrieval receipts.

| Station | August 2023 | August 2024 | August 2025 | August 2026 | December 2026 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Port Townsend | 0 | 744 | 240 | 744 | 600 |
| Friday Harbor | 717 | 744 | 744 | 0 | 0 |
| Seattle | 0 | 0 | 0 | 0 | 0 |
| Tacoma | 744 | 744 | 744 | 722 | 600 |
| Bremerton | 0 | 0 | 0 | 0 | 0 |
| Budd Inlet | 0 | 0 | 0 | 0 | 0 |

Seattle and Bremerton did not list a water temperature sensor. Budd
Inlet had no sensor list. Friday Harbor and Port Townsend did list
thermometers. We required three Augusts and the December sample at
80% or better. Only Tacoma qualified.

## How close did we come through day 14?

The [replay](memory.md) used 2016–25 for the calendar estimate
at the same hour and date. The memory method adds the average
temperature difference from that calendar over the last 72 hours,
letting the adjustment decay with a 14-day time constant. Holding
means repeating the latest measurement. [Inputs](windows.json)
were cut off two or six hours before each 03 UTC start. The
public thermometer archive can be revised. These replays cannot
establish which versions had arrived at the time.

Errors are root mean square differences in °C. Smaller is closer.
The middle 80% gives signed memory errors, with negative values
indicating a forecast that was too cold. Read the [full results](scores.json)
for individual days, start errors, bias, overlaps and missing data.

| Month | Delay | Days | Pairs | Hold | Calendar | Memory | Middle 80% |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| August | 2 h | 1–3 | 338 | 0.426 | 0.569 | 0.335 | −0.46 to +0.38 |
| August | 2 h | 4–7 | 454 | 0.442 | 0.614 | 0.371 | −0.61 to +0.24 |
| August | 2 h | 8–14 | 800 | 0.413 | 0.636 | 0.425 | −0.70 to +0.01 |
| August | 6 h | 1–3 | 338 | 0.364 | 0.569 | 0.333 | −0.46 to +0.37 |
| August | 6 h | 4–7 | 454 | 0.344 | 0.614 | 0.370 | −0.60 to +0.24 |
| August | 6 h | 8–14 | 800 | 0.364 | 0.636 | 0.423 | −0.70 to +0.01 |
| December | 2 h | 1–3 | 288 | 0.106 | 0.746 | 0.198 | −0.29 to +0.03 |
| December | 2 h | 4–7 | 384 | 0.195 | 0.788 | 0.358 | −0.54 to −0.12 |
| December | 2 h | 8–14 | 672 | 0.562 | 0.772 | 0.517 | −0.66 to −0.12 |
| December | 6 h | 1–3 | 288 | 0.106 | 0.746 | 0.205 | −0.30 to +0.02 |
| December | 6 h | 4–7 | 384 | 0.195 | 0.788 | 0.365 | −0.54 to −0.13 |
| December | 6 h | 8–14 | 672 | 0.562 | 0.772 | 0.520 | −0.66 to −0.12 |

The August 13 start had only 50 of 72 hours. Four earlier starts
had a gap in the subsequent observations. Only August 16 met
the full two-week coverage requirement. All four December starts
qualified. We count every available pair. Week two has 506 unique
August hours and 384 in December. Repeated hours are dependent.

At two hours of delay, day 14 gave 0.433 °C error in August versus
0.398 holding. In December it gave 0.562 versus 0.666. The week-two
spread narrowed in both months, yet almost the entire middle 80%
on day 14 was too cold. The mixed performance and missing observations
rule out adoption.

## How did NOAA do over its own 72 hours?

[NOAA's SSCOFS evaluation](https://tidesandcurrents.noaa.gov/ofs/publications/noaa_70292_DS1.pdf#page=25)
identifies Tacoma station 9446484. The unique forecast point `tccb`
lies 17.7 m away in Commencement Bay. We checked the coordinates and
layers on all ten original runs. Only full hours strictly after file
publication, within 72 hours of the same nominal start, entered the
[comparison](official.md). There were 69 possible hours after the
first August file arrived and 68 after the first December file.
No agency comparison was made after hour 72.

| Month | Matched hours | Hold, 2 h | Memory, 2 h | Hold, 6 h | Memory, 6 h | NOAA at assumed depth | Best to worst profile bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| August | 323 | 0.431 | 0.340 | 0.365 | 0.338 | 0.827 | 0.155 to 1.717 |
| December | 275 | 0.107 | 0.198 | 0.107 | 0.205 | 0.862 | 0.587 to 2.979 |

The sensor sits 1.38 m below mean lower low water. We interpolated
the model at 3.465 m below its surface, the nominal immersion at
mean sea level. Tides change the actual immersion. The bounds allow
a different depth every hour after seeing the thermometer. They are
diagnostic. In August a more favorable depth could reverse the result.
In December the local estimates beat even the favorable bound, but
holding did better. There is no verified live head-to-head win.

## Does this test the protected Chinook screen?

No. Every one of 27 distinct complete August dates and 22 in December
had a mean inside the 4–18.5 °C temperature range. None of the 1,226
unique measured hours used in the replay crossed either limit.
All daily estimates agreed with the temperature screen. With no
excursions, the [test](habitat.md) cannot establish whether they
would detect one. It did not check salinity, fish locations or catches.

## Were the gauges in the right place?

The [location audit](geometry.md) compared NOAA positions with the
actual section selected by the solver. [Mapped distances](locations.json)
use UTM zone 10N. One invalid display polygon was excluded. A straight
line outside the display mask does not establish a physical barrier.

* At Seattle, Tacoma and Bremerton, using NOAA coordinates instead
  of the region's rounded points selected the same channel and level
  section in each case. The offsets were 75, 40 and 469 m. Exact
  distance along each channel would change, relevant to a dissolved
  tracer. Seattle's link to the nearest model line included 10.2 m
  outside mapped water.
* NOAA [removed Budd Inlet station 9446807](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9446807/details.json)
  in December 1996. The historical comparison point is 4.30 km from
  that gauge. The solver samples section 15 of the Dana to Budd Inlet
  channel there. The historic gauge would sample section 13. Its
  configured 2.5 km search distance applies from the supplied point
  to the channel, so it cannot catch the incorrect coordinates.
  Exclude that location from any new historical score until corrected.
  The [region](../../../regions/puget-sound/region.toml) does not
  poll it. It appears in neither the [three live gauge forecasts](../../../ui/src/ui/review/GaugeOutlook.svelte)
  nor the [three-station comparison](../scorecard_20261225/second/README.md).
* Port Townsend provides stage about 175 m away. Friday Harbor
  supplies a boundary near Deception Pass **29.4 km away**, beyond
  the mapped extent at the gauge end. It is a proxy. Verify its
  phase with independent nearby observations before interpreting the
  local flow there. Moving the outer boundary to the gauge on the
  basis of distance alone would change the network.

The [solver](../../../python/fdmr_plugins/open_network/__init__.py)
samples sections for levels and distances for tracers. The
[station check](../../../python/fdmr_runner/network_run.py) requires
more than 100 readings for a water-level score. The separate gauge
outlook uses station IDs. None of these held-out points drives
a channel, a gate at this site or a habitat calculation. This audit
changed no station, forecast, shoreline or historical result.

## Reproduction

Run from this directory on Python 3.13. `python tacoma_heat.py` checks
the offline results from the saved windows. The [tests](../../../python/tests/test_sound_heat.py)
check clocks, vertical support, complete dates, seasonal failures and
locations. Rebuilding source extracts uses the original captures,
their recorded names and `fetch.jsonl` manifests. The original
[Columbia capture](../columbia_thermal_20261227/README.md) includes
`netcdf.jsonl` in its base and `extra` folders. The NOAA data can
change. Use the stated revision with the project Python libraries,
NumPy, h5py, Shapely and pyproj for source extraction.

```text
python sound_source.py COOPS COLUMBIA
python tacoma_inputs.py COOPS SEASONAL COLUMBIA
python tacoma_heat.py
python sound_locations.py DETAILS
```
