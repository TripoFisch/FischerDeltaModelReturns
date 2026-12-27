# Water and fish observations in Venice Lagoon

**One temperature does not describe the whole lagoon.** In 2022–25,
65 of 590 pairs of shallow samples taken within an hour of each other
gave different model habitat ratings for seabass and seabream. We
tested whether issued weather could help us estimate local temperature.
It helped over the first three days but made the second week worse.
Neither finding supports filling the missing temperature across the
public map.

These six studies started on 27 December 2026 UTC at
`22d54cfc9ffc6381be1101120cd405f5f053aca3`. They separate observed differences, a weather
replay and actual fish surveys. No change to live forecasts or fish
ratings was made.

## What could we observe?

We used the regional environmental agency ARPAV's
[Venice Lagoon survey archive](https://www.arpa.veneto.it/dati-ambientali/open-data/idrosfera/acque-di-transizione/acque-di-transizione-laguna-di-venezia-monitoraggio-ecologico).
The [water source plan](protocol.md) and [fish source plan](fish.md)
led to two public datasets. Both credit ARPAV and carry Creative
Commons Attribution terms. The [inventory](inventory.json) records
the metadata, links, retrieval times, column names and original file
hashes, including the published fish resource paths resolved on the
production portal. We made the selections and calculations below.

* The [probe records](https://opendata.arpa.veneto.it/dataset/acque-di-transizione-laguna-di-venezia-monitoraggio-ecologico-dati-sonda) span 2011–25 in this
  study. We used the eight files from 2018 onward with consistent
  columns for depth, water temperature, salinity, date and time. These
  are sampling visits. The archive describes corrections to some
  older files. We have no evidence of precise real-time availability
  or an explicit time zone for these clocks.
* A [CNR series at Ottagono Alberoni](https://catalogue.itineris.cnr.it/dataset/water-temperature-and-salinity-at-ottagono-alberoni-oa-station-in-the-lagoon-of-venice-it-2024)
  describes five-minute measurements from November 2023 to July 2024.
  It cannot meet the two-year rule for a continuous daily test. We
  consulted the metadata only.
* The [fish files](https://opendata.arpa.veneto.it/dataset/acque-di-transizione-laguna-di-venezia-monitoraggio-ecologico-fauna-ittica)
  include 2011 and 2014 tables with species as columns. We excluded
  these from the comparison of replicates. ARPAV's
  [2017–19 monitoring report](https://www.arpa.veneto.it/temi-ambientali/mare-e-lagune/rapporti-mare-lagune/acque-di-transizione/rapporti-finali-e-documenti-di-classificazione-laguna-di-venezia/risultati-monitoraggio-ecologico-2017-2019---laguna-di-venezia.pdf/%40%40download/file#page=94)
  describes shore seine sampling and changes across earlier monitoring
  cycles. The files for 2018–19, 2021 and 2024 report area, replicate,
  species, count and biomass. They do not establish that every
  unlisted species was checked in a comparable way across years.

## How far apart were water measurements?

The [comparison plan](pairs.md) used paired readings in °C and PSU
on the same probe row. Of 12,844 rows, one was invalid, 1,639 were
deeper than 0.50 m, 106 repeated a reading and 51 had conflicting
values at a common depth and time. We set aside 9,945 other samples
after choosing the shallow reading closest to 0.25 m per station
and date, leaving 1,102. All shallow depths had negative signs.
We used the reported depth without inferring a vertical datum.
No station code moved more than 100 m in the published coordinates.
Thirty stations met the four-date and three-quarter coverage rule
in both 2024 and 2025.

We paired two sites only on the same survey date, at most an hour
and 0.10 m apart in the reported sampling time and depth. RMS gives
additional weight to large differences. The middle and upper values
below are the median and 90th percentile of absolute differences.
These are differences between samples, not errors against a model.

| Period | Pairs | Dates | Sites | Water °C, RMS | Median and 90th °C | Salt PSU, RMS | Median and 90th PSU | Different combined rating |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018–21 | 432 | 67 | 29 | 1.01 | 0.6 and 1.8 | 3.97 | 1.9 and 6.2 | 23 of 432 (5.3%) |
| 2022–25 | 590 | 94 | 104 | 1.01 | 0.5 and 1.6 | 3.35 | 1.7 and 5.4 | 65 of 590 (11.0%) |

The [temperature and salt factors](../../../regions/venice-lagoon/fishing.toml)
changed separately in 61 and four later pairs. With equal weight per
survey date the combined disagreement was 5.4% earlier and 8.2% later.
Both periods also exceeded 0.5 °C and 1 PSU with either weighting.
The [paired results](pairs.json) include coverage and exclusions.
Samples on the same date can share a station and a measurement.

## What did the fish survey find?

We [checked the 997 fish rows](occurrence.md) for a station, date,
replicate and consistent sampling area. The first period had 87
samples at 20 sites over ten dates. The second had 155 at 22 sites
over 12 dates. Each reported 150 m². These figures count replicates,
including repeat visits, not unique lagoon area.

| Species | Samples recording fish in 2018–19 | Samples recording fish in 2021 and 2024 |
| --- | ---: | ---: |
| European seabass | No entry | 2 on one date |
| Gilthead seabream | 7 on four dates | 7 on four dates |
| Adriatic sturgeon | No entry | No entry |

**No explicit zero counts** appeared for these species. An omitted
species is unknown. None of the 242 samples matched a shallow probe
by the same date, station code and coordinates within 100 m. The
[aggregate results](occurrence.json) cannot verify a fish prediction
or tell us how a recreational fishing trip went.

## Did issued weather improve the water estimate?

We [selected survey dates](weather.md) using the number of qualifying
sites, before checking weather. Thirty sites had enough earlier data
to fit a seasonal cycle. We aimed for the two best-covered dates in
each quarter of 2024 and 2025. We used [NOAA GEFS](https://registry.opendata.aws/noaa-gefs/)
control forecasts of air temperature at 45.5° N, 12.5° E. Both the
index and the original forecast message needed to be available by
21 UTC on the start date. Each issue was from 12 UTC that day.

[Of 896 requested fields](weather.json), 888 met the cutoff. The
April 29 and 30, 2024 samples lost leads 13 and 14 respectively.
We excluded both dates altogether. The remaining 14 survey dates
covered 125 observations at 28 sites. Six dates were in 2024 and
eight in 2025. Only 2025 supplied a second-quarter check.

The [replay](heating.md) fit a local annual cycle to 2018–22 water
observations. The trial gave three quarters of the weight to that
estimate and one quarter to the mean of four forecast air temperatures.
It used no observed target weather. We compared with holding the
last published annual-file reading, 97 to 372 days old at the target
(median 279). This deliberately old control cannot stand in for a
live thermometer. A comparable water forecast from another system
is unverified. GEFS supplied weather inputs only.

| Lead | Last archive RMSE | Seasonal RMSE | Weather RMSE | Weather bias | Middle 80% of weather errors | Wrong temperature factor, seasonal and weather |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Days 1–3 | 7.806 | 1.808 | 1.756 | −1.00 | −2.67 to +1.05 | 90 and 78 of 375 |
| Days 4–7 | 7.806 | 1.808 | 1.838 | −1.05 | −2.88 to +0.92 | 120 and 99 of 500 |
| Days 8–14 | 7.806 | 1.808 | 1.918 | −1.12 | −2.98 to +1.07 | 210 and 197 of 875 |
| Day 14 only | 7.806 | 1.808 | 1.833 | −1.10 | −2.79 to +0.73 | 30 and 32 of 125 |

Errors are in °C. Negative means too cold. Early error fell by 2.9%,
below the required 5%. Equal date weighting gave 1.744 °C against
1.835 early and 1.917 against 1.835 in week two. RMSE in both the middle and last
bands rose relative to the seasonal estimate in each year.
[All leads and checks](heating.json) use the same 125 observations.
Predicting them repeatedly adds no independent evidence. Each target
is a visit on that date, with no exact lead to a known UTC hour.
No issued Sturgeon water temperature was validated here.

## Reproduction

Install the project Python packages and NumPy. The following commands
check saved evidence offline. The last recomputes every temperature
prediction from the [survey windows](windows.json) and archived weather.
See the [regression tests](../../../python/tests/test_lagoon_habitat.py).

```sh
python veneto_sources.py
python lagoon_pairs.py
python lagoon_samples.py
python forecast_air.py
python lagoon_heating.py
```

Full extraction requires the original 23 ARPAV downloads including
the catalogues, a fetch.jsonl with name, url, sha256, retrieved and
modified fields, and the GEFS archive with requests and Rasterio
GRIB support. Run in a separate checkout. The download step can
reuse existing GEFS receipts. Later revisions may fail the checks.

```sh
python veneto_sources.py SURVEYS
python lagoon_pairs.py SURVEYS
python lagoon_samples.py SURVEYS
python survey_windows.py select SURVEYS
python survey_windows.py capture GEFS
python forecast_air.py GEFS
```
