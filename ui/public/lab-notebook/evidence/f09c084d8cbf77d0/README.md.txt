# Large striped bass in two Bay and Delta fish surveys

**One small part of Suisun Bay has a large influence on the historical
season.** From 2016 through 2025 the Delta Juvenile Fish Monitoring
Program had 109 positive samples in the model's Bay reach. Of these,
107 were close to the line our survey importer draws between Suisun Bay
and the western Delta. In the broader Bay Study, none of 31 positive
Bay samples were that close to the line. We cannot apply the first
survey's calendar across the estuary with confidence.

A positive sample means at least one recorded striped bass with fork
length of 457 mm or more. It is a size class, with no inference about
age or legal size. A sample is one survey operation. Its result depends
on the net, location, effort and fish present. A survey detection rate
does not tell an angler the chance of a bite. We found no directly
matched competitor for this question. The tests below are historical,
using potentially revised measurements. **Keep the public habitat rules
unchanged.** The more recent estimates are worth following locally.

## What went into the test?

We used [LTMRdata 2.2.1](https://github.com/sbashevkin/LTMRdata/tree/3e1b1a3a0f81e4e0f6ffd3d3da471513c5e1ba2b),
Bashevkin, Nguyen, Macfarlane, Tham, Mitchell and Khanna (2026),
from the [Interagency Ecological Program survey archive](https://doi.org/10.6073/pasta/0cdf7e5e954be1798ab9bf4f23816e83).
The survey data are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
These are new aggregates for 1980–2025. All six studies were registered
on December 27, 2026 UTC on 714714e4ad1587cd01b1d2a3422587ff30f2db25.
The [older study](../fish_history/README.md) helped set the fishing
model's monthly weights using the larger archive. That agreement cannot
establish future accuracy.

The [support study](protocol.md) checked 46,895 Bay Study samples and
226,691 Delta program samples. Date and time agreed where the clock was
known. The Delta program had 520 samples without a time. Dates sufficed
for these tests. We retained explicit zero catches and omitted 537
samples outside the three reaches, 71 with unknown bass size and four
whose records showed both an empty net and fish. Those four conflicting
IDs stopped the first extraction. We excluded them before calculating
support. Neither study had missing quantities for striped bass.

| Survey and model reach | 1980–2005 | 2006–15 | 2016–25 |
| --- | ---: | ---: | ---: |
| Bay Study, Bay | 135 / 20,991 | 40 / 9,427 | 31 / 7,555 |
| Bay Study, Delta | 39 / 3,802 | 13 / 2,774 | 3 / 2,346 |
| Bay Study, river | No samples | No samples | No samples |
| Delta program, Bay | 1,029 / 34,134 | 107 / 17,543 | 109 / 18,079 |
| Delta program, Delta | 18 / 55,577 | 11 / 46,776 | 2 / 39,841 |
| Delta program, river | 0 / 6,963 | 0 / 4,187 | 0 / 2,979 |

Each cell shows large-bass detections / valid samples. Only the Bay reach
met the minimum of 200 samples and 20 detections in each period in each
survey. The river results describe seine samples. We cannot conclude that
the river lacked large fish. The [inventory](inventory.json) includes
counts by method, exclusions and data receipts.

The [Bay Study](https://github.com/sbashevkin/LTMRdata/blob/3e1b1a3a0f81e4e0f6ffd3d3da471513c5e1ba2b/data-raw/Baystudy.R#L235-L248)
and [Delta program](https://github.com/sbashevkin/LTMRdata/blob/3e1b1a3a0f81e4e0f6ffd3d3da471513c5e1ba2b/data-raw/DJFMP.R#L175-L188)
estimate numbers by length when a subset is measured. The original
samples with a large fish included two Bay Study and 134 Delta program
detections involving a fractional count. We count a positive once.
The [direct measurement check](measured.md) found **285 large fish in
261 Bay Study samples** among 69,932 striped bass measured. Exactly the
same sample IDs were positive in both tables, with no invalid lengths
or counts among these measurements. This checks the extraction for the
Bay Study only. See the [measured lengths](length-check.json).

## How much of the Bay is represented?

The [location check](spatial.md) held gear and survey labels apart and
used the [original reach boxes](../fish_history/areas.toml). The exclusion
below removes observations within two kilometres of the shared longitude
boundary at matching latitudes. It changes neither coordinates nor the
hydraulic model. Some stations have moved.

| Bay detections left after the boundary exclusion | 1980–2005 | 2006–15 | 2016–25 |
| --- | ---: | ---: | ---: |
| Bay Study | 127 / 135 | 38 / 40 | 31 / 31 |
| Delta program | 5 / 1,029 | 2 / 107 | 2 / 109 |

In the latest period a single station accounted for 56 of the 109
Delta program detections. Midwater trawls in Suisun Bay accounted
for 107 of 109 across three station codes. The other two were beach
seines elsewhere. The Bay Study recorded detections across five Bay
areas. It alone passed the geographic check. The [area and station
summary](footprint.json) includes the counts after removing the station
with the most positive samples. The remaining tests compare each survey
over its own sampled waters.

## Can we anticipate what a survey will find?

The [seasonal test](calendar.md) predicted the chance of a positive
sample conditional on survey and gear. We fitted fixed calendars on
1980–2004 and left 2005 as a buffer. The shared calendar used a common
monthly shape. The local calendar learned a separate shape per survey
and gear. Both keep the average rate appropriate to that gear in the
training data. These are reconstructed probabilities. The live habitat
model reports relative suitability.

The [follow-up](renewal.md) kept the old shared monthly shape but updated
the average detection rate with ten recent years. It skipped the previous
year to allow for late reporting. We had already seen the earlier results
on the same periods. This follow-up needs a fresh test.

| Survey and period | Observed positive samples | Shared expectation | Local expectation | Updated expectation |
| --- | ---: | ---: | ---: | ---: |
| Bay Study 2006–15 | 40 | 62.5 | 63.7 | 43.0 |
| Bay Study 2016–25 | 31 | 47.2 | 46.9 | 33.9 |
| Delta program 2006–15 | 107 | 441.9 | 469.8 | 194.5 |
| Delta program 2016–25 | 109 | 464.3 | 492.0 | 125.7 |

An accurate total can hide mistimed predictions. The Brier score averages
the squared difference between each sample's predicted probability and
the observed 0 or 1. Lower is better. Positive samples were rare, so even
a forecast that always predicts a low chance can score well. The final
column removes the month effect from the updated method.

| Survey and period | Shared | Local | Updated | Updated without months |
| --- | ---: | ---: | ---: | ---: |
| Bay Study 2006–15 | 0.0042148 | 0.0042182 | 0.0042198 | 0.0042276 |
| Bay Study 2016–25 | 0.0041171 | 0.0040994 | 0.0040961 | 0.0040851 |
| Delta program 2006–15 | 0.0065532 | 0.0066271 | 0.0061213 | 0.0061129 |
| Delta program 2016–25 | 0.0064902 | 0.0065568 | 0.0059918 | 0.0059920 |

Separate monthly shapes failed. Updating the rate helped the Delta
program against both old calendars in both decades, even skipping an
extra year. It did not reliably help the Bay Study. The new rate without
any month effect did better in two of four periods and in three of four
when skipping an extra year. The updated yearly Brier scores ranged from
0.00192 to 0.01179 in the latest Delta program decade. Do not promote
either method. A useful next test is whether independent observations
around the Suisun Bay boundary show the same seasonal pattern.

[Calendar results](calendar-results.json) and [updated results](renewal-results.json)
give yearly errors, changes when each year is omitted in turn, mean
negative log likelihood, monthly expectations, ranking and a second
check excluding fractional positives. All 52,604 evaluation samples
were scored. Calendar predictions for a given day are the same at
leads of 1 to 14 days. Counting them fourteen times would exaggerate
how much we know.

### Holding the last observation

For a separate check we assumed reporting took 180 days. The last survey
day with the same station and gear supplied a detection rate, with a
maximum age of 730 days at issue. In 2016–25 at day 14 the held rate had
a Brier score of 0.00783 against 0.00411 for the local calendar on
7,535 Bay Study samples. The Delta program comparison gave 0.00790 and
0.00656 on 18,079 samples. Median ages at issue were 200 and 181 days.
The [aggregate inputs](calendar-inputs.json) include ages and support
at leads 1, 3, 7 and 14 days. Holding a months-old survey observation
is a weak baseline. Historical publication dates are unverified.

## Does the salinity rule hold up?

[This screen](salinity.md) found too little evidence to answer.
[Survey metadata](https://github.com/sbashevkin/LTMRdata/blob/3e1b1a3a0f81e4e0f6ffd3d3da471513c5e1ba2b/publication/metadata_templates/attributes_survey.txt)
uses dimensionless salinity. Both [Bay Study](https://github.com/sbashevkin/LTMRdata/blob/3e1b1a3a0f81e4e0f6ffd3d3da471513c5e1ba2b/data-raw/Baystudy.R#L257-L259)
and [Delta program](https://github.com/sbashevkin/LTMRdata/blob/3e1b1a3a0f81e4e0f6ffd3d3da471513c5e1ba2b/data-raw/DJFMP.R#L164-L165)
imports convert conductivity to practical salinity. The latter drops
conductivity before June 2019. We kept missing readings separate and
excluded six out-of-range readings.

At fixed station, gear and calendar month, the Bay Study had only seven
positive samples in 2006–15 and ten in 2016–25 in groups that encountered
both sides of the 0.5 threshold. The Delta program had none and then 48.
Neither covered both periods adequately. [Surface readings](salt-support.json)
describe water at sampling. They cannot establish the conditions at net
depth or serve as inputs to an earlier forecast. Leave the existing
salinity response unconfirmed.

## Reproduce from this folder

The first two commands need only the committed aggregate files and
Python 3.11 or later. Each command checks existing results instead of
overwriting them. Test code is in the [survey checks](../../../python/tests/test_striped_bass_study.py).

```sh
python -B bass_calendar.py
python -B bass_renewal.py
python -B bass_samples.py /path/to/capture
python -B bass_locations.py /path/to/capture
python -B bass_salt.py /path/to/capture
python -B bass_lengths.py /path/to/capture
python -B bass_calendar_inputs.py /path/to/capture
```

The final five commands additionally require pandas 3.1.2, pyreadr 0.5.9
and the pinned survey objects outside the repository. Put the original
files under their names from `inventory.json` and its two receipts as
JSON lines in `fetch.jsonl`. Put the measured-length object and its
single receipt from `length-check.json` in `lengths/` with a separate
`fetch.jsonl`. Verify SHA-256 before reading. No R code is run. The
sample tables are local. Annual aggregate cells are year, method, month,
number of samples and positives. Paired held cells are method, month,
number of samples, positives and total squared error of the held rate.
