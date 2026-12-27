# Can we predict the water temperature a fish experiences?

We have a **new two-week test at five Delta gauges**, with four river
thermometers tracked separately. We saved the estimates before the
forecast began. We have no result yet. This experiment can tell us how
well the temperature at a thermometer can be predicted. Temperature
throughout a channel, fish presence and catch require other checks.

## Why we needed a new start

A correct test must use the weather forecast that was available when the
water prediction was made. The runner's [working store](../../../python/fdmr_store/__init__.py)
keeps one version per source, site, quantity and time. Fetching the same
time again replaces its previous write time. Even a value that happens
to be identical can lose its evidence of availability.

We checked 31 daily starts at 08:00 UTC from November 27 through December
27, 2026. At 17 starts the following two weeks were complete. The
[read-only inventory](availability.json) could recover **zero** starts
with a full set of forward weather variables demonstrably received in
time. At the December 27 cutoff, all four weather fields had at least
192 hourly records written after the cutoff in the queried window. The
agency's actual coverage cannot be inferred from this snapshot.

The same problem affects thermometer history. We required 20 hourly bins
in the past 25 hours with a latest reading no more than two hours old.
The right column ignores write times at each individual start but keeps
the December 27 inventory cutoff. It illustrates how an apparently usable
history can include information unavailable at forecast time.

| CDEC water thermometer | Starts with proof of receipt out of 31 | Using measurement time alone |
|---|---:|---:|
| Mallard Island | 0 | 17 |
| Rio Vista | 0 | 17 |
| Beldon Landing | 0 | 28 |
| Holland Cut | 0 | 30 |
| Old River at Highway 4 | 19 | 30 |
| Turner Cut | 0 | 30 |
| Freeport inflow | 0 | 29 |
| Lisbon inflow | 26 | 31 |
| Vernalis inflow | 31 | 31 |
| Mokelumne inflow | 30 | 31 |
| Rough and Ready Island inflow | 26 | 31 |

Airport observations covered at least 601 of the last 720 hourly bins
for each of the four [archived weather quantities](../../../python/fdmr_adapters/noaa_weather.py)
at Sacramento, Stockton and Travis. The Rush Ranch observations in this
window were all written too late for this cutoff. None of the six test
gauges could be verified at that particular 08:00 start. We left
Martinez out of both experiments. [Original inventory plan](protocol.md).

## One forecast made before any outcomes

After the inventory we registered a [separate forward test](prospective.md).
A fresh snapshot arrived at 08:42:11 UTC. The file was sealed at 08:43 UTC
for 09:00 UTC on December 27. New receipts supported Mallard Island,
Rio Vista, Beldon Landing, Holland Cut and Turner Cut. Old River's last
reading was 2 hours 45 minutes old. Freeport's was 3 hours 45 minutes old.
Both missed the cutoff. The other four river inputs qualify for diagnostics.

The weather issue at 07:21:22 UTC supplies the first 184 hours of air
temperature, dew point, wind speed and cloud cover. We used the project's
surface heat calculation, with a fixed 5 m mixed depth and five-day
exchange time. Those two assumptions need testing. For hours 185–336
we repeated the final weather day and calculated sunlight for each date.
The weather forecast therefore drives only part of the two-week trial.

The [receipt](receipt.json) covers 336 hourly targets per site through
09:00 UTC on January 10. The predicted series and original input files
remain private. After January 12 UTC, compare on matched temperatures
against holding the last reading and holding the previous 25-hour mean.
There is no verified competing forecast for these points. A single winter
test cannot justify a rollout.

## Checking the evidence

Use revision 655be17056a5ff3effa822545798df178f2385a2 with Python and NumPy.
[The capture script](capture.py) reads only the specified series. It takes
a SQLite path and emits gzip bytes on stdout. The inventory uses the
08:00 cutoff. For the forward capture only, the hour of END in that script
was set to 9 before running it at the source. A later live query cannot
recreate overwritten rows. Preserve compressed bytes and a file ending
in .json.receipt beside each .json.gz containing filename, SHA-256 under
sha256 and UTC retrieval seconds under retrieved.

Run `python -B availability.py PATH_TO_THERMAL_JSON_GZ` here against the
original [inventory](availability.py) snapshot. For the forward run use
[forecast](prospective.py) with the decompressed snapshot and the original
retrieval timestamp. The command to seal a new file rejects later attempts.
The preserved file digest covers both controls, all estimates and times.
The [offline checks](../../../python/tests/test_delta_thermal_study.py)
use artificial series to test timing, gaps, mixed issues, continuation
and the read-only snapshot. No measured outcomes have been scored.
