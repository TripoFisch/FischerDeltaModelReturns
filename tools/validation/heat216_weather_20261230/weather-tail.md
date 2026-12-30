# Weather time coverage

## Which clock stops first?

The historical [forcing reconstruction](../delta_sky_runs_20261230/driver.py) supplied forecast air temperature and wind, and used pre-issue weekly cycles for cloud and dew point. Dew point was capped at air temperature. A one-day launch adjustment bridged to the forecast. There were three or eleven modeled quarters before the first future weather knot, depending on the age of the cycle. Those quarters are launch estimates. Even after the join, interpolated quarters are model inputs, not independent weather observations.

| Water issue minus weather cycle | Number of launches | Last archived weather | Last water output | Last joint score |
|---|---:|---:|---:|---:|
| 8 h | 6 | +334 h | +336 h | +334 h |
| 6 h | 1 | +336 h | +332 h | +332 h |

The six older cycles reached the extraction limit before the water model finished. The other launch was 19 November. It had enough weather support for the requested endpoint but the historical water clock ended four hours earlier. No pair supports an exact 336-hour result. The day-fourteen counts in [skyspan-checks.json](skyspan-checks.json) include only the supported portion. The raw temperature runs which reach +336 held the last meteorological point for the final eight quarters. These quarters were excluded from scoring.

## Reproduce the cause before expanding the data

1. In [single.py](../delta_sky_runs_20261230/single.py), forecast_hours is 343. The array begins at the cycle itself and stops at forecast hour 342. [native.py](../delta_sky_runs_20261230/native.py) and [availability.py](../delta_sky_runs_20261230/availability.py) request one 390-key inventory page for each product. Every saved page ends at the hour-342 index and reports truncation. The local bundle cannot establish whether hour 345 was published by launch. [driver.py](../delta_sky_runs_20261230/driver.py) also filters knots to the requested output window. [forcing.py](../delta_sky_heat_20261230/forcing.py) expects the fixed collection.
2. Check the [saved field descriptions](bundletail.json). Temperature at two metres and both horizontal wind components at ten metres are instantaneous at forecast hour 342. The total cloud field is an average over hours 336 through 342, which describes the preceding interval only. The test did not substitute that field for the weekly cloud cycle.
3. In a new extraction, use [metwindow.py](metwindow.py) to calculate the required upper sample for each issue. With a cycle eight hours old the last requested output is at cycle hour 344. The adjacent three-hour knots are 342 and 345. Request at least 346 hourly entries, including hour zero. Keep hour 345 as an interpolation bracket even though its valid time is an hour beyond the desired output. With a cycle six hours old, 343 hourly entries already cover the endpoint.
4. Follow inventory continuation pages or query exact product keys. Obtain both files and their indexes for the applicable cycle and hour, including pgrb2.0p25.f345 and sfluxgrbf345.grib2 when needed. Require a positive length and independent evidence that each object was available before issue. Check field identity, source cycle, coordinates, units, temporal kind, wind derivation and the point product against the archived manifest. Reject missing, late, duplicated or mixed-cycle inputs. Keep publication stamps separate from retrieval receipts. No later observation can substitute for a missing forecast.
5. For instantaneous levels, use a timely exact sample or its immediate timely neighbors. For interval means, require a contiguous partition of the requested period. Do not extend a mean forward or treat a partial interval as if the whole period were known. Verify the archived interior, retain the original input and score digests, and score an extension separately only where water and observations also exist. A new water replay is required for the missing hydraulic tail in November.

## Different production path

The 2.1.5 production path in python/fdmr_runner/delta.py uses configured National Weather Service forecasts, can repeat the last day and can hold an observed mean for unavailable fields. The separate missing-weather branch in python/fdmr_plugins/dsm2/operated_quality.py can use a weekly cycle when sufficient historical weather is present. The single-cycle GFS archive above belongs to research. It says nothing about the current length of a live NWS feed. Any future switch should record issue, valid interval, provider, availability, actual fetch and extrapolated time per field before claiming full forecast support. No live endpoint, archive or runtime option changed here.
