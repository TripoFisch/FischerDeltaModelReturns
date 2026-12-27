# Water inputs, habitat and public forecast records

The [release plan](protocol.md) uses the same measured scores and
the same historical forecast issues. It checks delivery. It cannot say
whether the next forecast is closer to a thermometer, a fish survey
or a tide gauge.

## Which changes are included?

* In the [three estuaries](../network_salt_units_20261227/README.md),
  fixed salinity inputs now enter transport as chloride. Older tidal
  salinity fields there are unreliable. The correction preserves units
  and precision. The assumed concentrations still need checking.
* The [Golden Horn](../network_weather_20261227/README.md) receives
  estimated freshwater from the existing rainfall model. This is a
  modelled flow. The Venice rivers and barriers remain unchanged.
* The [habitat reader](../humboldt_habitat_20261227/README.md) selects
  the Sturgeon Delta output. It distinguishes missing inputs, true zero
  scores, protected species and closed dates. In the new calculations
  the feeding score stays empty when habitat cannot be assessed on an
  open day. Old reports retain the original values.

The Northwest river adapter is available for research. No live region
selects it. Neither the heat experiments nor the catch trials change
the operational model. The deployment does not run a replacement
forecast. New water inputs take effect separately with the next
scheduled calculation in each region.

## Checks before switching

The candidate is [cbefe667](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/cbefe667bea525a1cdcd551303cfdfd1941287a6).
The [GitHub checks](https://github.com/TripoFisch/FischerDeltaModelReturns/actions/runs/52099544906)
cover the viewer, Python, module boundaries and Rust. The staging
check matched 16,562 files to the committed source. The production
environment passed 256 targeted tests, the schedule check and all
41 interface blocks with 165 ports. A separate build on scratch
storage kept the large notebook off the smaller working volume.
The staged viewer matched the build byte for byte. The browser's
numerical module and interface schema retained their previous hashes.

All 131 settings files matched the model source. Only three differed
from the previous viewer. These were the tidal files for the Bosporus,
Humboldt Bay and Mississippi–Atchafalaya. All 284 earlier notebook
records and their evidence matched. The candidate includes another
54 studies, bringing the total to 338. This delivery report follows
the build it measures.

## What reached the public site?

All four CI jobs passed. On December 27, 2026 UTC the runner switched
under its forecast and experiment locks. The new viewer contained
3,325 files. Both previous rollback copies were checked afterward.
The independent notebook site verified the same manifest. A second
public check fetched that manifest, all 54 new pages and records,
the index, coverage and 196 distinct evidence files. The HTML main
content and the exact evidence bytes matched.

* Viewer manifest SHA-256 `92f8e46d133a466afe098905b92cb6cd5b243da7ef93e30db3dd5297c4a18e79`
* Notebook manifest SHA-256 `606e9f8ad3e6ba96d3e318d7c9470f158c77273da9fe40034f98df903359bb07`

Both [Chrome](chrome.json) and [Edge](msedge.json) checked all nine
regions at 11:26–11:27 UTC. The most recent issues available were
09:45–10:45 UTC, before the switch. Across eight reports, 45 rows
gave positive ratings, 21 showed closures, 60 covered protected
species and 18 lacked water inputs. The Rhine–Meuse correctly showed
no report. The Bay–Delta reader used the Sturgeon variant. No open
zero score occurred in this sample. The [prior reader tests](../humboldt_habitat_20261227/README.md)
cover zeros and missing data separately. Checking the next scheduled
outputs remains necessary.

Each browser also opened 16 forecast tables. Of the 224 day rows,
170 had measurements. The same readings supported 166 comparisons
with the last reading and 46 comparisons with DSM2 or the original
NOAA input. The other 54 rows stated that no matching measurements
were available. Counts refer to rows across quantities and lead
times. They do not count independent forecasts or stations.

## Reproduction

Run [public_reports.py](public_reports.py) here with Playwright, Chrome
and Edge installed. Choose new output names. The [regional](forecast-days.json)
and [shared](shared-days.json) measurements are exact copies of the two
committed viewer files. The website can change. The browser receipts
retain cycle IDs, response hashes and table counts. Repeating this later
does not recover individual historical responses. The original deployment
also needs the release operator's private runner and prior applications.

```sh
python public_reports.py chrome new-chrome.json
python public_reports.py msedge new-edge.json
```
