# Fish observations and missing water in Humboldt Bay

**The northern slough was much warmer than the entrance.** In May through
August of 2016 and 2017, 4,450 of 5,487 matched hours in Mad River Slough
reached 18 °C, where the halibut rule changes. Both estimates from the
bay entrance missed all 4,450 hours. We cannot fill the missing habitat
field by borrowing the entrance temperature.

Five investigations registered on December 27, 2026 UTC started from
`93d1287a1ea43464a6ada6508c29091f4e0bf1c7`. Two reporting changes
passed. Keep fish weights, heat equations and issued files unchanged.

## Where do we have measured water?

The [inventory plan](protocol.md) required at least 80% of two complete
months. The [USGS Humboldt Bay study](https://pubs.usgs.gov/of/2022/1076/ofr20221076.pdf#page=15)
sampled about one metre below the surface. We checked March 5, 2016
through September 10, 2019 using approved, unqualified USGS readings
at exact UTC quarter hours. Parameter 90860 carries practical salinity
in the agency description despite a missing unit field. We used those
values directly and kept conductance separate. The paired column counts
both temperature and salinity at the same time. Month counts exclude
both partial endpoints.

| Station | Temperature | Salinity | Paired readings | Paired months passing |
| --- | ---: | ---: | ---: | ---: |
| [Mad River Slough](https://waterdata.usgs.gov/monitoring-location/USGS-405219124085601) | 119,104 | 108,515 | 108,477 | 35 of 41 |
| [Hookton Slough](https://waterdata.usgs.gov/monitoring-location/USGS-404038124131801) | 110,371 | 95,524 | 95,491 | 31 of 41 |

We excluded 7,655 off-clock samples per Hookton series without rounding.
The Hookton salt and conductance files for January 1 through April 2,
2019 were empty in both CSV and JSON. The thermometer location is just
16.5 m from the channel, yet 7.2 m of the connecting line falls outside
the display polygons. Exclude this match until the shoreline is verified.
This alone cannot establish a real barrier. At Mad River Slough the full
29.4 m connection to the model line is in mapped water. This is a tidal
slough in the bay, separate from the Mad River.

At [NOAA North Spit](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9418767.json?expand=sensors,details)
the thermometer is 1.23 m below mean lower low water. Its connection
to Samoa Channel is 68.3 m. The tide model uses this station for level.
It has no measured temperature or salinity input there. Of 744 August
hours in each year, 744, 743, 590 and 693 respectively passed in
2023–26. The 2025 record falls short. December 1–25, 2026 had 589 of
600. The interior sondes ended in 2019. No current interior comparison
was established.

**Competitor comparison is N/A.** We checked all 87 positions in each of
two [NOAA West Coast](https://www.tidesandcurrents.noaa.gov/ofs/wcofs/wcofs_info.html)
72-hour station forecasts, August 1 and December 1, 2026 at 03 UTC.
The nearest point is offshore, 4.32 km from North Spit and over 12 km
from either slough. Neither file met the 1.5 km limit. These two files
do not rule out other products. The [inventory](inventory.json) contains
the exact source URLs, sensor support and locations.

## Can we fill the temperature field?

In the [heat study](entrance.md) we compared simultaneous temperatures.
One method used North Spit directly. The other combined incoming water
and air in a single well-mixed volume. Below, each error pair gives
the average and 90th percentile absolute difference in °C on identical
hours. Early covers April 2016 through December 2017. Late covers January
2018 through August 2019.

| Time | Hours compared | Coverage | Entrance | Water and air | Hours at or above 18 °C missed by both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early, May–August | 5,487 | 92.9% | 6.67 / 8.80 | 6.94 / 8.49 | 4,450 |
| Early, other months | 9,108 | 96.3% | 2.47 / 5.30 | 2.44 / 5.50 | 1,170 |
| Late, May–August | 2,893 | 49.0% | 6.35 / 8.60 | 6.54 / 8.36 | 1,853 |
| Late, other months | 4,490 | 51.7% | 2.44 / 5.10 | 2.72 / 5.49 | 412 |

Neither qualified. In the early summers the entrance alone put 4,559
hours in the wrong halibut band. Adding air still missed 4,507. Neither
raised a false warm alarm. Both late groups fall below the 70% coverage
requirement. January through August 2019 lacked usable entrance water
even at six-minute resolution. The [full results](heat.json) include
monthly counts, bias, temperature limits for the protected screen and
the larger sample for entrance water alone. These are retrospective
comparisons at zero lead. No forecast, persistence comparison or catch
skill can be attributed to them. Test local solar heating, shallow
water depth and tidal residence on independent data before adoption.

## Where are the fish?

For the [fish study](fish.md), [Boeberitz (2026), Cal Poly Humboldt](https://digitalcommons.humboldt.edu/etd/2592/)
reports 23 acoustically tagged green sturgeon in Humboldt Bay, seven
from the northern population and 16 from the southern one. Across
609 visual and drone surveys the study recorded 1,335 breaches in the
northern bay. A fish can breach repeatedly. Activity peaked in July
through September. Absence of tag detections in the Mad and Eel rivers
cannot imply the fish were absent there.

The model includes all twelve months. It cannot identify that peak
from its calendar alone. The August 2024 through December 2025 study
does not overlap the USGS archive. The public abstract provides no
individual water matches or receiver uptime. The full-text request was
denied. The [Cal Poly catalogue](https://fish.humboldt.edu/) lists
a separate 1960–70 bay trawl survey, but we could not verify complete
deployments, zeros, dates and matched water. Neither catch skill nor a
change to the protective screen is supported. See [aggregate evidence
and isolated software cases](observations.json).

## What the reports were getting wrong

The [missing data test](missing.md) found 18 open species-days without
habitat scores across six regions. All 18 had a numeric zero in the
separate feeding advisory. Each region contributed three days, covering
halibut, Columbia white sturgeon, Hudson striped bass, red drum, bonito
and the Venice target. Another 45 target days had positive habitat
scores and 21 were closed. Protected species contributed 60 days.
These are model records from nine regional cycles on December 27,
09:00–10:00 UTC. They cannot measure catches.

Retain a null feeding score with an explicit unavailable state when
habitat is unknown on open days. All 226 such simulated cases passed.
Comparisons preserved 226 actual zeros, 226 positive inputs and 186
closures across 12 targets, plus independent warning fields. See the
[original](control.json) and [candidate](candidate.json) checks.

The [source test](variant.md) found the Bay report still read the DSM2
comparison at the root of the 09:15 UTC publication. Sturgeon's own
Delta has conductivity and salinity. Its temperature is missing. In
each of 15 daily rows, switching to Sturgeon removed Delta support for
shad, fall Chinook, green sturgeon and winter Chinook. Other reaches
remain visible. White sturgeon and striped bass still have Delta
scores. Retain explicit selection of the Sturgeon files. Both
[desktop browser runs](browsers.json) showed the same 144 daily rows
across eight regions and an explicit empty state for the Rhine.
A missing Sturgeon file or mismatched issue displayed no scores. The
page distinguishes missing water, computed zeros, closures and missing
reaches. The replay used isolated files, without changing past reports.

## Reproduction

Use Python 3.11 or later with the repository's Python modules, NumPy,
Shapely 2.1+, pyproj, h5py, Playwright, Chrome and Edge. Work here
with the scripts from this study. Each private input folder needs the
exact original files and a `fetch.jsonl` receipt with `name` plus the
fields under that name in the saved receipts. Use the union of the
inventory and heat receipts for WATER, observations for FISH and the
published receipts in control for REPORTS. Live URLs can change.
Original reports and observation files stay outside Git. From the
study directory run the following with the baseline Python package
on the import path, then switch to the revised package and reader
for the last two commands. Existing results must match exactly.

```sh
python humboldt_water.py WATER
python humboldt_heat.py WATER
python humboldt_fish.py FISH
python humboldt_compare.py REPORTS
python humboldt_compare.py REPORTS --candidate
python check_fish_report.py REPORTS
```

The [offline tests](../../../python/tests/test_humboldt_habitat.py)
check the coverage gates, time order, bands, warning behavior and
saved comparisons without private inputs.
