# New York striped bass, measured in fishing trips

**Striped bass were reported on 438 of 1,017 qualifying boat trips
in 2021–25.** The striped bass calendar, scaled using earlier fishing
trips, expected about 246. Even a flat rate from the earlier sample
came a little closer. The big miss was the change in how often
anglers encountered fish between periods.

The data describe individual anglers who said striped bass was their
first target in the Hudson and Raritan estuary. Many of the fish
were released. A positive result means the angler encountered at least
one striped bass, whatever its size. Some anglers shared a trip
or fished on the same day. These samples do not estimate how many
fish were in the water or how well all anglers did.

Three studies registered on December 27, 2026 UTC used revision
`2c413af12eb527d4f11546e4c291d5fca22b6455`. These are historical diagnostics. The
New York model assigns a weight to a season. It does not issue a
catch probability. We tested the seasonal pattern in isolation.
**Leave the model and fishing advice unchanged.**

## Where could we measure both catches and unsuccessful trips?

The [source screen](protocol.md) found a usable sample in
[NOAA recreational fishing interviews](https://www.fisheries.noaa.gov/recreational-fishing-data/recreational-fishing-data-downloads).
The [survey dictionary](https://apps-st.fisheries.noaa.gov/st1/recreational/MRIP_Survey_Data/MRIP_Survey_Variables_CAL2026.xls)
identifies the Hudson and Raritan estuary as area D and records the
interview date, fishing hours, the first species targeted and separate
catch details. We required the inland category as well, and a New York
or New Jersey interview. The agency records pair species code 8835020102
with striped bass, [Morone saxatilis](https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=167680).
The taxonomic identifier is 167680 where recorded.

The [shore](interviews.md) and [boat](boats.md) screens kept separate
samples of hook and line interviews. Both required the reported
duration to fit before the interview on the same date. On boats this
included the time away from the dock. Grouped catch, imputed
interviews, conflicting totals and missing catch records did not
qualify. A recorded release counts even when no fish were available
to inspect. We counted a zero for striped bass only when the interview
recorded no fish or only other species. A missing interview contributes
nothing. The interview location cannot locate the actual catch.

| Sample | Years | Trips | Hours | Trips with bass | Distinct days with bass | Kept fish | Released fish |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shore | 2014–19 | 125 | 367.5 | 12 | 4 | 1 | 48 |
| Shore | 2021–25 | 186 | 538.5 | 19 | 12 | 3 | 46 |
| Private and rental boat | 2014–19 | 583 | 2,331 | 142 | 70 | 65 | 346 |
| Private and rental boat | 2021–25 | 1,017 | 4,018.5 | 438 | 126 | 107 | 1,519 |

Before the check for unfinished shore trips, the earlier sample had
142 interviews with 12 positives. Excluding planned additional fishing
time left 125 and the same 12 positives. The minimum was 15. Only
boats qualified. See the [first screen](initial-support.json),
[completed shore screen](support.json) and [boat screen](boat-support.json).
The [survey redesign](https://www.fisheries.noaa.gov/recreational-fishing-data/transitioning-new-recreational-fishing-survey-designs)
began in 2013. We retained earlier years for inventory and excluded
2020 from comparisons. No 2026 samples were opened.

## How well did the calendar predict the season?

The [test plan](calendar.md) held out 2021–25 from fitting. In the
2014–19 boat sample, 142 of 583 interviews reported bass (24.4%).
In 2021–25 the rate was 43.1%. Average fishing time changed from
4.00 to 3.95 hours per angler. Interviews with a fish to inspect
and reports of released fish can have different biases. Shared or
unknown catches excluded 138 earlier and 532 later interviews.
A further 69 earlier and 175 later interviews had adjusted or
partial counts. The mix of interview sites, fishing parties, targeting
and conditions can also change. We cannot attribute the increase to
a change in fish abundance.

| Period of year | Earlier positives / trips | Later positives / trips | Later rate | Calendar expected | Flat expected |
| --- | ---: | ---: | ---: | ---: | ---: |
| April and May | 72 / 309 | 249 / 593 | 42.0% | 145.8 | 144.4 |
| October and November | 56 / 204 | 161 / 341 | 47.2% | 87.0 | 83.1 |
| Other months | 14 / 70 | 28 / 83 | 33.7% | 13.2 | 20.2 |

The two peak seasons had higher encounter rates than the other
sampled months. The size of the contrast mattered. A single multiplier
turned the [model weights](../../../regions/ny-harbor/fishing.toml)
into probabilities with the same average as the flat control on
earlier trips. The other trial estimated a rate for each month,
pulling it toward that earlier average by adding the equivalent of 40
trips. All three methods ran low. No eligible interviews covered
January or February. July and August together had only three later trips.

| Method | Expected positive trips | Mean error in percentage points | Brier score | Equal weight per sampled month |
| --- | ---: | ---: | ---: | ---: |
| Flat earlier rate | 247.7 | −18.7 | 0.2802 | 0.2871 |
| Scaled Sturgeon calendar | 245.9 | −18.9 | 0.2815 | 0.3175 |
| Earlier monthly rates | 269.3 | −16.6 | 0.2741 | 0.2844 |

The Brier score averages the squared difference between predicted
probability and outcome (one or zero). Lower is closer. The scaled
calendar beat the flat rate in two of five years. Across the 37
sampled year-months its middle 80% of signed rate errors ran from
−88.2 to +18.4 percentage points. Small monthly samples and clustering
can make that range wide. Most trips fell in the peak months.
Giving each sampled year-month equal weight made the seasonal
score worse. The monthly alternative beat both controls in all five
years but improved on the flat score by just 2.2%, short of the 5%
rule. The [complete scores](season.json) include every yearly omission.

**No live head-to-head result.** We did not identify a matching
issued competitor or the time at which an earlier interview could
have been used as a held reading. The flat rate is a historical
control. No method used water or weather. A monthly weight is the
same whether evaluated one or fourteen days before a particular date.
It cannot establish daily forecast skill. This test also leaves
closures and the rest of the habitat model out of the calculation.

## Other sources checked

* The [New York fisheries program](https://dec.ny.gov/nature/animals-fish-plants/hudson-delaware-marine-fisheries/striped-bass)
  samples spawning adults from April through June with seine and
  electrofishing equipment. The July–November series tracks young of
  the year. They cannot be combined into a year of adult detections.
  New York’s [angler instructions](https://extapps.dec.ny.gov/docs/remediation_hudson_pdf/hrcoopanglerelogbook.pdf)
  explicitly ask about trips with no fish. The program description
  offers a way to submit records and seasonal reports, without a
  verified public series of individual trips paired with effort.
* [Hudson River Park's traps](https://hudsonriverpark.org/the-park/parks-river-project/science/research/fish/)
  use crab pots and minnow traps. Regular sampling predates the public
  [file catalogue](https://hudsonriverpark.org/the-park/parks-river-project/science/research/report-and-data-archive/).
  The archive listed seven eligible fish spreadsheets from 2019 to
  2025, one year short of the required minimum even with perfect
  records. We used the published index only. The direct file index
  request was blocked. We used no individual park records or 2026 results.
* [O’Brien and colleagues](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0242797)
  studied 66 tagged adults from two spawning reaches. The two groups
  differed in timing in 2017 but the same difference did not appear
  in 2018. Separate histories upstream and downstream deserve attention.
  The [Dryad archive](https://datadryad.org/dataset/doi%3A10.5061/dryad.6hdr7sqxt)
  documents two seasons and separate egg totals combining May and
  June. The site requires login for individual files. Neither the
  adult tracking window nor the aggregate egg counts can support
  this daily test. We used only paper and dataset metadata.
* [New Jersey’s Raritan and Sandy Hook inventory](https://dep.nj.gov/njfw/fishing/marine/raritan-sandy-hook-complex-fishery-resource-inventory/)
  describes a monthly sampling design with 16 trawl stations, 12
  gillnet stations and 16 seine stations drawn by area or depth.
  These are planned counts. No sampled negatives follow from them.
* NOAA’s [recreational survey handbook](https://www.fisheries.noaa.gov/s3/2025-03/MRIP-Data-User-Handbook_March_2025_update.pdf.pdf)
  describes weighted estimates. A coastal fishing estimate or
  two-month survey wave cannot establish effort in the Hudson for
  a particular day. An intercept site alone cannot tell us where
  someone fished.

## Reproduction

Use Python 3.11 or newer from this directory. The four commands
use [grouped shore data](monthly.json), the [initial screen](initial-monthly.json)
and [grouped boat data](boat-monthly.json). No interview identifiers,
personal data or individual fishing locations are in those files.

```sh
python interviews.py --initial
python interviews.py
python interviews.py --boat
python bass_season.py
```

To repeat the raw screen, supply a local capture directory as the
positional argument to each interview command. The folder should
contain the ten original [NOAA archives](https://apps-st.fisheries.noaa.gov/st1/recreational/MRIP_Survey_Data/CSV/)
for 2000–25, schema.xls, public.html and fetch.jsonl with one line per
source receipt keyed by name. Retain the URL, retrieval time, last
modification header and SHA-256 in the grouped files. Later agency
revisions or retrieval times may differ. Keep the original interviews
private. See the [tests](../../../python/tests/test_hudson_bass.py).
