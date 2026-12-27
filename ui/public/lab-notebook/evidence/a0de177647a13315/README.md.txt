# Bonneville Dam, adult Chinook and the water they pass through

**The spring timing curve came early every year from 2020 to 2025.**
Within April and May, the halfway point implied by Sturgeon's monthly
habitat weights came 6 to 13 days before half of the observed adult Chinook
had passed the dam. This is evidence about the timing of passage at
Bonneville. It does not tell us whether a fish was available to an angler
further downriver.

These are historical tests using reconstructed inputs. The published
model has a seasonal multiplier, not an issued daily count forecast.
We used the weights unchanged to test timing. To compare daily counts
we scaled the weights to the preceding years' average total. No future
run size was used in a prediction. None of these results enters the
published forecast scores.

## Fish observations

Using the [original rules](protocol.md), only the fall window had adequate
support. Thirteen of 21 full spring seasons failed the completeness check
and no test year had both a valid spring and eight valid training years.
One fall date was missing in 2017. The [April–May check](spring.md) was
registered separately after that finding. We kept every other method
unchanged. Both windows then had four eligible seasons in 2015–19 and
six in 2020–25. There were 39 forecast starts per spring and 85 per fall.
Each start covers the next 14 days. They overlap.

Mean absolute error in days on the six later seasons. The dates mark the
first 10%, 50% and 90% of cumulative counts during each stated window.

| Period | Curve | 10% | 50% | 90% |
| --- | --- | ---: | ---: | ---: |
| April–May | Existing season factors | 21.0 | 8.8 | 2.3 |
| April–May | Previous decade by date | 5.2 | 2.7 | 2.0 |
| Aug 1–Nov 15 | Existing season factors | 16.3 | 1.5 | 23.8 |
| Aug 1–Nov 15 | Previous decade by date | 2.5 | 2.8 | 3.3 |

The existing fall curve places the halfway point close to the measured
date. In all six seasons it put the first 10% too early and the 90% point
too late. The timing of the return
in the estuary may differ. Check local observations before changing
the regional season.

For each start, the most recent count allowed is three days before the
first forecast day. The candidate adjusts a smoothed calendar using the
last seven available days. The table shows the average of the yearly
root mean square errors in adult fish per day. Smaller is better.

| Years | Season | Days | Calendar | Hold | Recent counts |
| --- | --- | --- | ---: | ---: | ---: |
| 2015–19 | April–May | 1–3 | 3,057 | 3,132 | 2,603 |
| 2015–19 | April–May | 8–14 | 2,976 | 3,791 | 2,902 |
| 2020–25 | April–May | 1–3 | 1,919 | 1,730 | 1,501 |
| 2020–25 | April–May | 8–14 | 1,923 | 2,725 | 1,731 |
| 2015–19 | Fall | 1–3 | 6,260 | 3,888 | 3,609 |
| 2015–19 | Fall | 8–14 | 6,244 | 6,583 | 5,198 |
| 2020–25 | Fall | 1–3 | 3,942 | 4,570 | 3,573 |
| 2020–25 | Fall | 8–14 | 3,897 | 7,354 | 4,023 |

In the later falls the adjusted curve improved on holding steady in
all six years in week two, but on calendar in only two of six. Day 14
RMSE was 3,930 adults vs 3,850 by calendar and 8,125 held. Later spring
day 14 was 1,749 vs 1,890 and 2,957. We did not advance the count model.
The [similar-temperature trial](passage-heat.md) failed as well. Only
234 of 510 later fall starts supported weighting by temperature. Where
that input was missing, the original count method ran unchanged.
The adjusted week-two errors of 4,012 in fall and 1,748 in spring
failed the 5% improvement test.

## Temperature

In the [first thermal test](temperature.md) we used the project
temperature attached to each fish report. The candidate carries the
last three days' average difference from the ten-year seasonal curve
forward, letting that difference decay. Spring day 14 RMSE in the later
group was 0.65 °C compared with 0.74 °C by calendar and 1.98 °C held.
All later observed April–May targets in the test fell into a single
temperature band. In the earlier group the model missed all ten
forecast pairs in the warmer band. Near-perfect agreement across all
days hides this failure. Temperatures in the fish table usually ended
in September and could not support a full fall check.

We then checked [two instruments](thermometers.md). In 2005–25 the
forebay monitor differed from the fish report by about 0.03 °C RMSE on
overlapping dates. It had similar gaps. Project scroll-case readings
differed by 0.52 °C in April–May and 0.71 °C in fall. They remained
separate. The original complete-block check passed for the forebay
in April and May, including 2026, but failed coverage in fall.
The project sensor lacked enough complete blocks in both seasons.

The [individual measured-day check](paired.md) removes only a lead
with no observation, while still requiring the original inputs and 80%
coverage at **every** lead. It uses the project thermometer exclusively.
The 2026 data had already been checked for completeness. This is an
additional sensitivity test, with no new independent year.

| Years | Period | Days 1–3 RMSE °C | Days 8–14 RMSE °C | Day 14 RMSE °C |
| --- | --- | ---: | ---: | ---: |
| 2020–25 | April–May | 0.51 | 0.71 | 0.73 |
| 2020–25 | Fall | 0.58 | 0.76 | 0.80 |
| 2026 | April–May | 0.53 | 0.88 | 0.95 |
| 2026 | Fall | 0.60 | 0.68 | 0.71 |

All four earlier and later groups passed that additional test. The
2026 fall result failed. On days 8–14 the calendar scored 0.667 °C,
the candidate 0.678 °C and holding steady 1.629 °C. Correct band
classification improved from 89.5% by calendar to 91.1%, but only
203 of 278 middle-band pairs were classified correctly. Retain this
as research evidence. No fishing or operational water change was made.

## Data and limits

Data courtesy of the U.S. Army Corps of Engineers via Columbia River
DART, Columbia Basin Research, University of Washington (2026).
We downloaded [adult daily counts](https://www.cbr.washington.edu/dart/query/adult_daily)
and [daily river conditions](https://www.cbr.washington.edu/dart/query/river_daily)
on 27 December UTC. The [run definitions](https://www.cbr.washington.edu/dart/metadata/adult)
separate spring and fall by date. Jacks are excluded. The
[environment definitions](https://www.cbr.washington.edu/dart/metadata/river)
separate dam and monitoring temperatures. Counts and temperatures can
be revised. Delayed reporting, particularly video review, can take more
than three days. A constructed delay alone cannot prove availability.
The earlier calendar years can enter the next year's history. Seasons
are evaluated year by year without training on later years.

We do not have matched, archived Sturgeon and external predictions at
this site. The [water forecasting service](https://www.cbr.washington.edu/inseason/water)
is distinct from the reconstructed calendar control. No head-to-head
result or catch success is claimed. No angler records were used.

## Verification

From this directory with Python 3.11 or newer, run the summaries against
the committed [counts](runs.json), [thermal tests](thermal.json),
[instrument tests](instruments.json) and [paired checks](paired.json).

```sh
python -I report.py
python -I check_thermal.py
python -I instruments.py
python -I paired.py
```

For a full rerun, use the exact public CSV queries recorded by year
under `inputs` in runs.json and instruments.json. Keep the responses
outside the repository. Name them BON2005.csv to BON2025.csv and
river2005.csv to river2026.csv. The original raw file digest includes
the retrieval footer. The content digest covers the header and data
records with LF line endings. The check compares content, so a new
retrieval time is allowed. Data revisions will fail the check. Given
those files at DATA, use fresh output paths outside the repository.

```sh
python -I passage.py DATA DATA/full.json
python -I passage.py DATA DATA/core.json --spring-core
python -I report.py --merge DATA/full.json DATA/core.json --check
python -I thermal.py DATA --check
python -I instruments.py DATA --check
python -I paired.py DATA --check
```

Each year has daily errors, sample counts, lead bands and signed 10th
and 90th percentiles. The temperature matrices have observed bands as
rows and predicted bands as columns, in order of increasing temperature.
They describe repeated predictions on overlapping days. Percentiles are
historical ranges and cannot guarantee a particular future interval.
