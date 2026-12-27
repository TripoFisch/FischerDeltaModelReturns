# Columbia water temperature near Longview

**A thermometer at Longview can tell us when a hot spell has arrived.
Repeating yesterday missed every tested rise into hot water in the second
week of the June and July replay.** This matters for the temperature bands
used in the [Columbia Chinook model](../../../regions/columbia/fishing.toml).
A temperature band describes conditions at that sensor. These trials
provide no evidence of how many fish passed, where they were or whether
they would bite.

Four studies on December 27, 2026 used revision
`48a71d3e28902bc7a3cc823ea84191e0f7748a43`. Each question was registered
before its results. Only NOAA's archived predictions below are issued
temperature forecasts. The Columbia tide model's [06 UTC publication](../field_outlook_20261227/inventory.json)
on December 27 provided depth without a water temperature field. All local
temperature methods here are historical trials. **Keep the live forecast
and fishing rules unchanged.**

## Where can we check?

The [source plan](protocol.md) called for at least 80% of the clock hours
in two Augusts. Using [NOAA CO-OPS](https://api.tidesandcurrents.noaa.gov/api/dev/),
we checked the hourly product and, when empty, the six-minute product.
We accepted only exact hours with all three flags clear. The counts are
hours with usable readings. Each August has 744 possible hours. December
covers December 1–25 with 600 hours.

| Station | Aug 2023 | Aug 2024 | Aug 2025 | Aug 2026 | Dec 2026 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Longview | 743 | 744 | 0 | 744 | 600 |
| Astoria | 744 | 0 | 0 | 0 | 0 |
| Each of Cape Disappointment, Skamokawa, Wauna, TEMCO Kalama, St Helens and Vancouver | 0 | 0 | 0 | 0 | 0 |
| Dodson upstream boundary, separate USGS series | 742 | 744 | 743 | 744 | 600 |

Only Longview qualified among the eight NOAA points. The [Astoria station](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9439040.json?expand=sensors&units=metric)
reported a quality alert. An empty product alone cannot establish that
an instrument is absent. [USGS Dodson](https://waterdata.usgs.gov/monitoring-location/USGS-453630122021400)
had approved August observations and provisional December data. It is
upstream and was kept out of all Longview estimates. These checks cannot
establish water temperature at the river mouth. The [inventory](inventory.json)
lists the gaps, clock, locations, profiles and source receipts.

## How close did the local forecasts come?

The [memory test](memory.md) used a seasonal average for each hour, adjusted
for how warm or cold the previous three days had been. The adjustment
fades over two weeks. The table gives root mean square error (RMSE) in °C,
so lower is closer. The held reading and unadjusted seasonal average are
separate controls. Error spread shows the middle 80% of the adjusted
forecast minus the observed temperature. A negative error means too cold.

| 2026 window | Assumed delay | Days | Pairs | Held | Seasonal | Adjusted | Error spread |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| Aug | 2 h | 1–3 | 432 | 0.482 | 0.625 | 0.458 | −0.34 to +0.77 |
| Aug | 2 h | 8–14 | 1,008 | 0.466 | 0.566 | 0.617 | −0.94 to +0.62 |
| Aug | 6 h | 1–3 | 432 | 0.325 | 0.625 | 0.479 | −0.37 to +0.80 |
| Aug | 6 h | 8–14 | 1,008 | 0.497 | 0.566 | 0.616 | −0.94 to +0.64 |
| Dec | 2 h | 1–3 | 288 | 0.288 | 1.586 | 0.368 | −0.54 to −0.08 |
| Dec | 2 h | 8–14 | 672 | 1.256 | 1.287 | 0.746 | −1.16 to +0.37 |
| Dec | 6 h | 1–3 | 288 | 0.364 | 1.586 | 0.392 | −0.57 to −0.11 |
| Dec | 6 h | 8–14 | 672 | 1.303 | 1.287 | 0.758 | −1.18 to +0.36 |

All ten starts supported 336 hourly targets each. Each historical calendar
hour had at least seven earlier years. The two delays reuse the same target
observations. The second week has only 528 different hours in August and
384 in December because forecasts overlap. Quantiles use nearest ranks
and describe the sample. They cannot establish independent confidence
intervals. The [daily results](scores.json) include bias, percentiles,
minimum, median and maximum error by start, coverage and band counts.

**Decline the adjusted forecast.** On day 14 with a two-hour delay,
December error fell from 1.718 to 0.576 °C and August error rose from
0.494 to 0.732 °C. Even the early August reduction against holding was
4.92%, below the required 5%. Restricting the sample to hours after
NOAA's file appeared changes that number. We kept both denominators.

## How close was NOAA over its own three days?

The [paired test](official.md) used ten original 03 UTC [SSCOFS
station forecasts](https://noaa-nos-ofs-pds.s3.amazonaws.com/). For each
72-hour horizon, only 68 or 69 whole hours were later than the file's
last modification time. This is an archive availability check. Actual
first delivery to an end user is unknown. At each nominal cycle the local
trial used only readings through its earlier cutoff. Readings come from
today's archive and historical delivery and revision status are unverified.

| Window | Matched hours | NOAA estimate | Profile limits | Held 2 h / 6 h | Adjusted 2 h / 6 h |
| --- | ---: | ---: | --- | --- | --- |
| August | 414 | 1.411 | 1.394–1.424 | 0.490 / 0.328 | 0.465 / 0.485 |
| December | 275 | 2.270 | 2.265–2.278 | 0.294 / 0.371 | 0.368 / 0.392 |
| Days 4–14 | 0 | N/A | N/A | See full window above | See full window above |

All values are RMSE in °C. NOAA's estimate here was cold by 1.35 °C
on average in August and 2.25 °C in December. The local replay was
closer even than the lowest error possible across NOAA's ten layers.
**Holding the last reading still beat the trial in three of four cases.**
The common August window at a two-hour delay passed by a narrow margin
(5.03% lower error than holding). Decline a forward comparison for this
trial. The live model has no Longview temperature forecast to rank.

[NOAA's assessment](https://tidesandcurrents.noaa.gov/ofs/publications/noaa_70292_DS1.pdf#page=31)
uses sensor depth. SSCOFS point `long` lies 239 m from the thermometer.
The [sensor record](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9440422.json?expand=sensors&units=metric)
places it 2.39 m below mean lower low water. [Local datums](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9440422/datums.json?units=metric)
give a mean sea level 0.614 m above that reference. We interpolated
between forecast layers at a nominal 3.004 m below the predicted surface.
Actual immersion changes. The profile limits bound the error if we could
choose the best or worst depth each hour with hindsight. They cannot
correct horizontal separation, sensor errors or uncertainty in delivery.
No direct operational win follows.

## Would the method warn of a change?

All August measurements in the first test were at least 20.5 °C and all
December measurements were below 18 °C. A constant band could look
perfect. The [separate test](changes.md) used June–July and September–October
in 2024–26. It compared replaying the last complete day at the same clock
hour with the three previous controls. A change means the observed target
is on the other side of 20.5 °C from the last available reading. Multiple
starts can describe one transition.

| Second week with 2 h delay | Pairs changing band | Different target hours | Misses holding | Misses seasonal | Misses adjusted | Misses repeating a day |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| June–July, into the high band | 711 | 393 | 711 | 438 | 445 | 711 |
| September–October, out of the high band | 792 | 504 | 792 | 0 | 0 | 584 |

Holding necessarily misses a change by this definition. The full confusion
matrices also count correct predictions and false alarms when conditions stay
in the same band. Qualifying years contributed 12, 0 and 12 early starts
and 14, 6 and 14 late starts. The three valid early 2025 starts fell
below six. Both reporting delays failed the error test. At a six-hour
delay the repeated day missed 711 of 711 early warming pairs and stayed
too hot in 552 of 671 late cooling pairs. Too few changes occurred in
the other direction for a balanced test in both windows. The three-day
and two-week counts are in [seasonal results](seasonal-scores.json).
**Reject daily repetition.** A useful next question is whether river
heat arriving from upstream or weather available at issue time can
anticipate a warming event.

## Reproduce

From `tools/validation/columbia_thermal_20261227` run the first two commands
with Python 3.11 or later for the offline replay. Inputs are in [selected
hourly series and profiles](windows.json) and [seasonal hours](seasonal-inputs.json).
Seasonal records are hourly arrays starting at `begin` in Unix seconds
UTC, with null for missing. Matrix rows are observed and columns predicted
in order below 18, 18 to below 20.5 and 20.5 or above, all in °C.

```sh
python -B longview.py
python -B thermal_changes.py
python -B intake_columbia.py /path/to/capture
python -B longview_sources.py /path/to/capture
python -B thermal_changes.py /path/to/capture/changes
```

The last three commands require the original HTTP captures. The 92 base
objects are listed in `inventory.json`, additional readings and profiles in
`windows.json` under `additional` and separate seasonal extracts in
`seasonal-inputs.json` under `receipts`. Place each named file in the base,
`extra` or `changes` directory respectively, with one JSON line per receipt
including `name` in `fetch.jsonl` for JSON and `netcdf.jsonl` for NOAA
station files. Keep the saved timestamps and SHA-256 digests. Refetches
can change. The complete original responses remain outside Git. Station
file checks used h5py 3.16.0 and NumPy 2.5.5. The saved outputs must
recompute without overwriting a prior result. The [offline tests](../../../python/tests/test_columbia_thermal_study.py)
exercise cutoff, source, sensor, hour, threshold and decision rules.
