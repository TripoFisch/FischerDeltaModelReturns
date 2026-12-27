# How close were lower Mississippi flow forecasts?

27 December 2026 UTC. Five experiments at `e9276b787dab32a64798438127ec063095722b6a`.
We could compare a local river calculation with a real, weather-driven
forecast out to two weeks. NOAA publishes even longer forecasts on
these rivers. The useful question is how much water passed each gauge.

**The local calculation helped for about two days at Baton Rouge.**
At one day the typical size of a miss, measured as root mean square
error, fell to 233 m³/s. A held reading missed by 449 and NOAA by
823. At two days the errors were 525, 832 and 872. By day three
NOAA was closer (943 against 964). At Belle Chasse the change in
the latest reading led the trial in the wrong direction often enough
to make it worse than holding steady in every band. NOAA did best in
week two at both stations. Neither local test passed.

## Forecasts and readings

These are errors in m³/s against actual measurements at 00 UTC.
Lower is better. The local trial is a replay with inputs cut off at
initialization. The competitor is an archived operational National
Water Model (NWM) forecast. No paired operational Sturgeon issue
is claimed. The last reading was at least two hours old. Each
forecast has fourteen daily targets. The last column shows the
10th and 90th percentiles of trial minus measurement. A negative
number means too little water was predicted. With six or seven
starts, the day-14 bounds are the smallest and largest errors.

|Gauge and day|Pairs|Hold last|NOAA NWM|Local trial|Trial error range|
|---|---:|---:|---:|---:|---:|
|Baton Rouge 1|6|449|823|233|−409 to +237|
|Baton Rouge 1–3|18|929|881|648|−1,268 to +429|
|Baton Rouge 4–7|24|1,881|1,270|1,580|−2,607 to +1,020|
|Baton Rouge 8–14|42|2,569|1,725|2,418|−4,078 to +1,472|
|Baton Rouge 14|6|2,818|2,057|2,743|−5,409 to +1,274|
|Belle Chasse 1|7|1,341|1,120|2,111|−2,019 to +3,361|
|Belle Chasse 1–3|21|1,315|1,223|1,980|−2,469 to +2,924|
|Belle Chasse 4–7|28|2,087|1,773|2,526|−3,229 to +4,039|
|Belle Chasse 8–14|49|3,213|2,262|4,026|−4,134 to +5,607|
|Belle Chasse 14|7|3,756|2,661|4,513|−7,957 to +6,824|

See [all days, individual starts, signed bias, ranges and failed
checks](matched.json). The Baton Rouge trial beat holding steady
on six of six starts during days 1–3, and NOAA on five. Using a
six-hour observation delay reduced the latter count to three.
The corresponding errors for days 1–3 were 924 held, 881 NOAA and
650 trial. At Belle Chasse these were 1,219, 1,223 and 2,109.
In week two with the longer delay, NOAA still beat both alternatives
at each station. Four of the 84 Baton Rouge targets recur in the
two December windows, leaving 80 different times. Belle Chasse has
98 distinct targets. Daily errors and adjacent stations share weather
and river conditions. This small sample cannot establish the likely
error in a different season.

## What qualified

1. **Station bulletins.** The [station check](protocol.md) used a
   [NOAA gauge directory](https://api.water.noaa.gov/nwps/v1/docs/)
   query around the five configured river locations. The Louisiana
   state listing timed out twice. The bounded query returned 275
   gauges. BRML1 and MBCL1 had empty forecasts. SMML1 had 56 valid
   stage forecasts. BTRL1 and MCGL1 had 112 and 56, with no USGS
   ID in either record. All 224 corresponding flow values were
   −999, a missing value. None qualified. No listing lay within one
   kilometre of the configured Wax Lake Outlet position. We did
   not turn heights into discharges. See the [inventory](bulletins.json).
2. **Separate streamflow product.** [NOAA documents](https://water.noaa.gov/about/nwm)
   four members of its long-range forecast per cycle, with weather
   from the Climate Forecast System. At [Baton Rouge](https://api.water.noaa.gov/nwps/v1/gauges/BRML1),
   [Simmesport](https://api.water.noaa.gov/nwps/v1/gauges/SMML1)
   and [Belle Chasse](https://api.water.noaa.gov/nwps/v1/gauges/MBCL1)
   NOAA links USGS gauges to reaches 19088319, 15169567 and
   22798749. The representative reach coordinates differ from the
   gauge coordinates by 1.91, 15.16 and 5.21 km respectively.
   These are reach predictions evaluated at linked gauges.
   Tides and managed diversions can affect that comparison.
   The [reach check](nwm.md) found 120 six-hourly points in each
   member and mean at the 06 UTC December 27 reference, ending
   January 26 at 06 UTC. Only 119 remained future on receipt.
   The short forecast had 16 future hourly points. The two medium
   requests returned empty here. We cannot infer permanent absence.
   See the [saved forecasts](nwm.json) and [archive listings](listing.json).
3. **Archive verification.** The [member comparison](archive.md)
   reproduced the four members and mean at +6, +12, +336 and +720
   hours on three reaches. All [60 checks](archive.json) agreed
   within 0.057 ft³/s. We additionally checked a December 10 file.
   All five files for +6 hours were published after their targets.
   They test the archive only. The historical scoring starts at +24.
   The [public archive](https://registry.opendata.aws/noaa-nwm-pds/)
   may change its retention. Earlier directories were accessible in
   this check. Each comparison requires the recorded files.
4. **Measurements.** The [eligibility check](gauges.md) kept 2,880
   exact hours for [Baton Rouge](https://waterdata.usgs.gov/monitoring-location/USGS-07374000/),
   2,835 for [Simmesport](https://waterdata.usgs.gov/monitoring-location/USGS-07381490/)
   and 2,866 for [Belle Chasse](https://waterdata.usgs.gov/monitoring-location/USGS-07374525/).
   Six, three and seven of eight dates qualified respectively.
   We excluded Simmesport and the upstream routing idea, which
   had only five common starts. The [USGS extract](discharge.json)
   records provisional flows in ft³/s, exact sample and version
   times, counts and receipts. We used source modification times
   to reject later revisions as inputs. These times cannot establish
   original receipt in Sturgeon. Later revisions may alter targets.
5. **Matched test.** The [registered trial](matched.md) keeps the
   last flow and adds a fading change from the preceding 24 hours.
   The agency prediction never enters that calculation. All 448
   [member records](members.json) were verified. Last modification
   in the public archive occurred 8.92–9.16 hours after the common
   00 UTC reference, at least an hour before every target. Thus
   each pair shares the nominal initialization and observation
   time, with different delivery times and potentially different
   information available. The local replay has no historical
   publication time. We cannot award an operational win.

## Reproduction

From the checkout root with Python 3.11 or later, check the frozen
records without any network connection. The river replay checks
the numerical summary from the saved member values and USGS extract.

```sh
cd tools/validation/gulf_river_20261227
python -B gulf_products.py
python -B gulf_members.py
python -B gulf_versions.py
python -B gulf_daily.py
python -B -m pytest -q ../../../python/tests/test_gulf_river.py
```

Full extraction also uses requests, NumPy and h5py. In a scratch
checkout put each original response under its receipt key and write
one receipt per line to `fetch.jsonl` with its `name` added. Separate
the station, reach, listing, member sample and USGS captures using
the corresponding JSON records. The first station and reach responses
are live products and cannot be reconstructed from today's endpoint.
Use the original captures for exact replication. The last two
commands retrieve and verify historical byte ranges. Use an empty
folder or reuse the original ranges. Check the SHA-256, entity tag
and modification time of each range against the saved receipts before
interpreting a repeat. A new retrieval will have different timestamps.
The scripts protect existing files and reject differences. In a separate
scratch copy use fresh output paths for new captures.

```sh
python -B gulf_products.py stations reaches listings
python -B gulf_members.py sample
python -B gulf_versions.py usgs
python -B nwm_parts.py historical
python -B gulf_daily.py historical
```

No recommendations about fishing follow directly from a flow score.
This tests one source of freshwater forcing for downstream habitat.
The public solver, release, issued data and scorecards were left intact.
