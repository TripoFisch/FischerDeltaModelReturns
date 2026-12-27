# River forecasts and fish habitat · 27 December 2026 UTC

How accurately can the forecast describe water where fish live? Check the
water first, then look for observations of fish with known sampling effort.
No catch forecast can be verified from these water measurements alone.

## Water temperatures and fishing

The nine publications in [the inventory](inventory.json) have nominal times
between 05:15 and 06:45 UTC. These are separate from the 06:00 cutoff
for the forecast accuracy test. A calendar date can be a partial day.

| Region | Target species with any rating / configured targets | Availability in this run |
| --- | --- | --- |
| San Francisco Bay–Delta | 4/4 | 15 calendar dates. Three targets had a positive rating and fall Chinook had only zeroes. The Delta itself lacked temperature. |
| Columbia | 0/3 | Three dates, tidal temperature and salinity missing |
| New York Harbor | 0/1 | Three dates, tidal temperature and salinity missing |
| Bosporus | 0/1 | Three dates, tidal temperature missing |
| Humboldt Bay | 0/1 | Three dates, tidal temperature missing |
| Mississippi–Atchafalaya | 0/1 | Three dates, tidal temperature missing |
| Venice Lagoon | 0/1 | Three dates, tidal temperature missing |
| Puget Sound | No targets | Protected Chinook only, no reported reach lists on the three dates |
| Rhine–Meuse | No targets | No fishing publication |

The target count requires a numeric value at a location. Zero means the
rule gave a score of zero. A missing field required by a rule skips that
reach. All eight target rules outside California's Bay–Delta require salt
and temperature together. The open tidal network publisher writes depth
and, when configured, salinity and a mixing diagnostic. It has no thermal
output. The river calculation needs release temperatures and weather.
A river with only temperature is assumed fresh. Protected species can also
have no output outside the rule's months. Missing lists cannot establish
absence of a species.

Sturgeon's Delta carries conductivity and salinity. There is no channel
temperature in the variant. Striped bass and white sturgeon ratings there
use salinity and season. The optional temperature check only flags values
outside the historical catch range when temperature exists. American shad
had scores on other rivers and none in the Delta. A rating is an indicator
of habitat. No daily series of catches and fishing effort appears among
the stored observations. Neither the habitat rating nor the separate bite
advisory has a verified chance of catching a fish.

The [adult sturgeon study](../cdfw_sturgeon/results.md) includes 4,047
effort-recorded net sets, 3,889 temperatures and only 170 salinities.
All but 19 of these sets were in August to October. Some seasonal rules
already use fish survey results. The [fish history](../fish_history/README.md)
contains no permission to release the restricted angler records. No new
use was made of them. Passage, gear-specific catches and recreational
catch per hour are separate endpoints.

The [ten-year comparison](../survey_wq/README.md) used an archival Delta
reference calculation with 71,312 salinity pairs. In the same period,
January 2015 through November 2024, the Delta survey archive gives 100,808
finite temperatures in 102,601 rows (98,580 surface, 1,178 bottom, 1,050
water column). These are observations before distance and time matching.
Zero can be paired with temperature in that calculation or with a present
Sturgeon Delta temperature output. The live store contains no historical
water or weather samples of the five checked quantities for those years.
This says nothing about archives outside this database. A dedicated
[heat study](../shallow_bay_heat_wind_surface_mixing_c30_20261208/RESULTS.md)
tested limited historical windows. It did not establish routine temperature
coverage at survey sites.

## Published forecasts

Apply [the shared-reach test](shared.md) alongside the [original fortnight
test](../forecast_horizons/fortnight.md). The variant ledger recorded only
the replacement Delta. The regular publication also contains the upstream
rivers, the Bay and coast. Compare only where both branches have a verified
publication and identical reach metadata. Exclude the regular Delta branch.
There were 118 eligible shared issues across 38 code identifiers, 34 regular
cycles with no matching variant, and 7,006 prospective rows without a
confirmed counterpart or unique point. Overlapping dates share weather.

| Added series | Gauges | Starts per gauge | Typical day 1 RMSE | Typical day 14 RMSE | Closer than the last reading on day 14 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Upstream discharge | 15 | 11 | 1.53 m³/s | 6.99 m³/s | 8/15 |
| Sacramento and Feather water temperature | 4 | 11 | 0.31 °C | 1.05 °C | 1/4 |
| Bay water temperature | 12 | 6–7 | 0.38 °C | 1.27 °C | 8/11 |
| Bay salinity | 2 | 6–7 | 1.25 PSU | 1.58 PSU | 0/1 |

Typical means the median gauge RMSE. Holding the reading uses only
captured observations on its own common sample. Offshore buoy 46012
has partial support and no complete run. Before station corrections,
the typical upstream temperature error was 0.46 °C on day 1 and 1.05 °C
on day 14. This is an internal comparison. The Bay uses NOAA water.
Across all issues with original NOAA input still available at the target,
the adjusted Bay temperature had lower RMSE at 10/12 gauges on both day 1
and day 2. Median errors were 0.37 vs 1.30 °C and 0.42 vs 1.35 °C.
Both salt records were closer on both days. The native comparison ends
partway through the second day. It uses a larger set of starts, shown
separately from the full-period result. No points are awarded for reach.

## River inputs and two experiments

In the original comparison the [historical assumptions](inputs.json)
show held values for all 36 discharge inputs across ten Willamette, four
Passaic and two Green River starts. On the Dutch branches 60 entries use
a Rijkswaterstaat forecast with continuation and 40 hold readings. In the
Delta 35 entries on seven dates describe Weather Service rain for
estimated tributaries. These counts refer to input records. A held input
does not prove an upstream service lacks a forecast.

All ten Willamette issues had higher RMSE on days 11–14 than on day 1.
No issue contributed over 24% of the late squared error. At both Passaic
sites all four starts worsened, but the largest start contributed 65–68%.
See [all 14 paired gauges](river-bands.json) for period RMSE on the
hold comparison's common sample. That sample differs from the full report.

Both registered replays failed their selection tests. [Short flow memory](flow-memory.md)
cut Willamette day 1 RMSE from 67.44 to 35.16 m³/s on the four later starts,
but on the first Green start it rose from 6.69 to 28.56. Only one river
had enough dates. A [daily water temperature cycle](thermal-cycle.md)
cut day 1 error by a median of 15.84% and 5.83% on the two splits
but raised days 2–5 error by 1.27% and 2.74%. At Gridley, late day 1 error
rose by 43.63%. Neither replay changed a live forecast. Look for actual
upstream runoff forecasts, release schedules and heat inputs before
extending these local adjustments.

## Reproduction

Use the runner environment at revision `94cb64c47282d4a0cc24044326f040103ede155b`
with these study files. The first four commands require the original
archives. Run from this directory with fresh output paths. The inventory
uses the then-current publications. Its recorded identifiers and file
hashes distinguish it from any later rerun. No source file is changed.

```sh
python inventory.py /srv/fdmr-data /srv/fdmr-data/scratch/survey_hist/obs.csv.gz /tmp/inventory.json
python inputs.py /srv/fdmr-data/store /tmp/inputs.json
python shared.py /srv/fdmr-data/store /tmp/shared.json
python replay.py /srv/fdmr-data/store /tmp/trials.json
python -I bands.py --check
python -I decide.py
python -I water_report.py --check
```

The last three commands use only committed results. Add `--website PATH`
to the last command to check the site checkout as well. The shared receipt
uses [the original column order](../forecast_horizons/README.md).
The replay file holds per-issue counts, history hashes and sums of
squared errors. Verification rebuilds each control value from the original
daily errors, then applies both frozen tests. Ten of the eleven dates per temperature
gauge have captured controls. There were 3,800
temperature pairs and 1,910 flow pairs, with no fallback hours.
