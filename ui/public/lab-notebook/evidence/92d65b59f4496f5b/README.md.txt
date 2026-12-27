# Can we predict a fish run from earlier years that started the same way?

**Keep the existing model.** Matching the level and change over
the latest available week passed both reporting delays only in
the earlier Bonneville April–May group. In the later group, the
earlier rule that adjusts the size of the run had smaller week-two
errors. At the Ballard Locks, picking similar past years still
overestimated average daily sockeye passage in week two in every test year with a three-day
delay. The average miss in the two-week total at that delay rose to 17,829 fish
compared with 5,132 using the earlier adjustment.

## What the counters showed

Week-two root mean square error in fish per day. Lower is closer.
Each row compares the same starts, reporting delay and target dates.
Bonneville values average the year scores equally. Ballard pools the
starts. Ballard’s local calendar already smooths the historical profile. At Bonneville the local calendar takes a simple average on the date. Delays are assumed. Each start predicts fourteen local dates.

| Run | Starts | Days late | Similar years | Equal weights | Prior adjustment | Local calendar | Hold last |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bonneville spring 2015–19 | 140 | 3 | 2544 | 2826 | 2844 | 2907 | 3859 |
| Bonneville spring 2015–19 | 140 | 7 | 2500 | 2826 | 2903 | 2907 | 4139 |
| Bonneville spring 2020–25 | 210 | 3 | 1816 | 1888 | 1772 | 1978 | 2855 |
| Bonneville spring 2020–25 | 210 | 7 | 1843 | 1888 | 1811 | 1978 | 3068 |
| Bonneville fall 2015–19 | 324 | 3 | 5393 | 6137 | 5297 | 6370 | 6706 |
| Bonneville fall 2015–19 | 324 | 7 | 5488 | 6137 | 5521 | 6370 | 7898 |
| Bonneville fall 2020–25 | 486 | 3 | 3899 | 3794 | 4064 | 3917 | 7442 |
| Bonneville fall 2020–25 | 486 | 7 | 3901 | 3794 | 4088 | 3917 | 8561 |
| Ballard 2015 and 2017–19 | 16 | 3 | 1587 | 1926 | 790 | 1926 | 1297 |
| Ballard 2015 and 2017–19 | 16 | 7 | 1446 | 1926 | 778 | 1926 | 1993 |

At Ballard with three days of delay the middle 80% of week-two
errors ran from 60 to 2,436 fish per day above the observations.
A weighted average of historical profiles cannot go below the
smallest historical value for that date. That limits its ability
to handle a small run. The [results](results.json) give the signed
error ranges, biases, absolute errors and year scores for each day,
each lead group and the fortnight total.

At Bonneville the earlier spring group excludes 2019 and the earlier
fall group excludes 2017 under the original source checks. The spring
groups cover 192 and 288 distinct dates, the fall groups 376 and 564.
Ballard covers 140. Starts overlap. These are
historical spreads with revised records and repeated test years.
They do not establish future coverage.

These replays measure fish crossing one place. They cannot tell
anglers whether fish will bite. We have no verified competitor
issuing matching daily passage forecasts. No 2026 passage series
entered the study. The seasonal weights in the fishing settings gave
us a reference. No operational forecasts or settings changed.

## Reproduce

Follow the [registered design](protocol.md). From the model root run
`python tools/validation/passage_analogues_20261227/analogues.py PATH`
with the archived Bonneville source folder. The script checks the
original digests and uses the existing Ballard transcription. The
committed summary contains no raw Bonneville series.

The [offline tests](../../../python/tests/test_passage_analogues.py)
cover cutoffs, aggregation, historical controls and verdicts.
