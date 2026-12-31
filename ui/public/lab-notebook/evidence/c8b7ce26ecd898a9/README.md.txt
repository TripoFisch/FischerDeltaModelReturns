# Can the Delta supply the water measured at its pumping plants?

The first historical check gives a reason to test water drawn from Clifton Court Forebay at Banks. Its modeled storage water reached the Banks station with lower error on all five sufficiently observed days. The same short replay also shows where whole-channel averages fail. A trial extending through 14 January is sealed separately. None of these water-quality alternatives changes the public model.

## Stations and limits

The [California DWR monitoring network](https://water.ca.gov/Programs/State-Water-Project/Operations-and-Maintenance/Water-Quality/Continuous-Monitoring-Stations) lists [HBP at Banks](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HBP), [BKS at Barker Slough](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=BKS) and [CPP at Cordelia](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=CPP). DWR describes [Clifton Court Forebay and Banks Pumping Plant](https://www.water.ca.gov/Programs/State-Water-Project/SWP-Facilities/Delta). The earlier [monitoring plan](https://rtdf.info/public_docs/Miscellaneous%20RTDF%20Web%20Page%20Information/Work%20Plans/MWQP_Jan-Dec2022_Workplan_Final.pdf#page=13) lists [HRO](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HRO). Every one of its 153 readings per quantity was missing. HBP was registered and collected as a second station. [TRP at Jones](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=TRP) checks another export project. We excluded Check 13 because its surveyed location misses the relevant modeled route by over 3.5 km.

* Each comparison uses the nearest segment along the identified route within 500 m of the sensor. We retain an alternate neighboring segment if it meets the same condition. The table uses the segment IDs from the frozen geometry. An instrument close to a line can still differ from its segment average.
* Hourly CDEC sensors 100 and 146 report electrical conductance in µS/cm and water temperature in °C. Conductance indicates dissolved salts. It does not directly measure salt mass. Keep exact standard-time hours converted to UTC. Reject wrong units, ambiguous rows, missing values, flags and mismatched observation times. The sensitivity check removing isolated jumps exceeding 500 µS/cm or 3 °C found none in the matched sets. Slower drift, calibration problems and sensor depth remain possible.
* Use each source's own pumping and concentration time series. Transport through the volume to the midpoint of each aqueduct segment. Missing earlier water stays missing. Compare only shared eligible hours. The reference uses the archived DSM2 Delta branch. Sturgeon channels are rebuilt from the corresponding Sturgeon Delta branch throughout. The original archived canal files in both versions point to DSM2 and are retained as evidence of that earlier wiring. The comparison is of the resulting canal water at a sensor. It cannot rank whole models. Recorded pumping is an input.
* At Banks, replace only the intake concentration with Sturgeon's Clifton Court pool water, keeping Sturgeon's pumping and route. At other intakes, estimate the last half-channel or route a flow-weighted supply through the whole feeder. A continuous spell of through-flow is required. A reversal leaves the estimate unknown. No site-specific gain, fitted delay or added surface heating is used.

## Historical replay

There are 153 possible hourly readings from 24 December 2026 16 UTC to 31 December 00 UTC, before the Delta 00:15 UTC issue. Other readings may already influence the reconstruction. The separate pump observations were downloaded after that period. We sealed the prospective predictions before opening the four-station alternative scores.

| Site and segment | Distance | Paired hours for conductance and temperature | Conductance RMSE, reference → Sturgeon channels | Temperature RMSE, reference → Sturgeon channels |
| --- | ---: | ---: | ---: | ---: |
| Banks HBP 6 | 55 m | 143 and 143 | 111.85 → 115.72 | 1.563 → 1.184 |
| Jones TRP 110 | 346 m | 152 and 152 | 140.97 → 144.01 | 1.646 → 1.155 |
| Barker Slough BKS 230 | 37 m | 122 and 144 | 131.54 → 131.54 | 0.841 → 1.034 |
| Cordelia CPP 265 | 1.4 m | 117 and 117 | 80.12 → 80.16 | 1.209 → 0.599 |

**Banks.** The pool yielded 69.89 µS/cm and 1.043 °C, down 39.6% and 11.8% from channels on the same 143 hours. Signed biases moved from +102.68 to +39.56 µS/cm and −1.045 to −0.902 °C. Both errors fell in all five 24-hour blocks with at least 18 pairs. The alternate segment 7 at 493 m had 142 pairs and the same five wins in both quantities, 116.20 → 69.95 µS/cm and 1.191 → 1.046 °C. The two segments share water. Count one window at one facility. Residence time from intake to the primary segment varied from 4.55 to 9.39 hours. A test on another issue must check whether the effect repeats.

**Jones.** The two alternatives changed conductance RMSE from 142.93 to 142.81 µS/cm over 147 pairs and from 143.63 to 140.38 over 143 pairs. Both worsened absolute conductance bias and failed the temperature day test. The earlier TRP result was known when registering this follow-up. Do not select either correction.

**North Bay Aqueduct.** The uninterrupted transport assumptions offered no usable alternative samples. The stations are linked, with about 20–23 hours of modeled travel to Cordelia. A more realistic tidal and local storage test needs to retain water through flow reversal. Zero support cannot count as zero error.

## Prospective issue and reproduction

[Initial capture](initial.json) and [forecast receipt](pump-lock.json) preserve sources and hashes. Predictions were sealed 31 December at 04:39:57 UTC before the nominal 06 UTC start. The carrier is the 01:15 UTC regional cycle. Contra Costa's one unsupported midpoint lasts 24 hourly slots after the Delta network's 00:15 issue. The 336-hour regional panel starts one hour later and includes 23 of them. This does not change the other intake clocks.

The forecast covers 336 hourly targets from 31 December 07 UTC through 14 January 2027 06 UTC. The reference and Sturgeon channels cover every target at all four sites. The pool at HBP and both feeder variants at TRP cover every target. The alternative North Bay estimates have no supported hours. Only HBP and TRP supplied a reading within twelve hours to hold steady. Score the first valid observed vintage and log later revisions. Require a complete horizon, at least 269 observed pairs, lower RMS and absolute bias on both quantities and a majority of daily wins with at least 18 observations per day. Further independent issues are needed before deciding on a model change.

Run with the runner environment, repository Python packages, private archived cycle, and retained original station responses. Use new paths for reports and new observations. The sealed prediction file stays unchanged.

```sh
study=tools/validation/canal_pump_views_20261231
region=regions/sf-bay-delta
export PYTHONPATH=python:$study
python -m unittest checks
python "$study/issue.py" "$region" "$cycle" "$obs/initial" "$trial" --verify
python "$study/compare_pumps.py" "$region" "$cycle" "$prior" "$new/pump-comparison.json"
python "$study/history.py" "$region" "$cycle" "$obs/initial" "$prior" "$trial" "$new/alternatives.json"
python "$study/pump_archive.py" "$obs/$timestamp"
python "$study/verify.py" "$trial" "$obs" "$new/score-$timestamp"
```

The first registration used [HRO and TRP](pump-comparison.json). The second used the [four-station replay](alternatives.json). Raw measurements, future predictions and individual verification records remain in the private archive. Fresh downloads may contain revisions. Reuse original captures for exact reproduction.
