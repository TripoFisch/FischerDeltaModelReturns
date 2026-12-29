# Predicting the tide two weeks ahead from earlier currents

**The most useful change was to keep a longer record of each tide and fit two extra lunar components.** A month of recent measurements let the calculation distinguish cycles that look similar over two weeks. The same calculation reduced velocity error at the Hudson River entrance without any change to the frequencies or fitting rule. It still struggled to tell when the surface and bottom flowed in opposite directions.

Each forecast predicts the next 14 days at both sampled depths from observations ending before launch. The extra history does not shorten the forecast. These are historical replays of the issue cutoff. We cannot verify when every observation or correction reached the original operator. The baseline is an earlier experimental tide fit. No matched two-layer forecast from DSM2 or another operational model was available. A direct comparison is N/A.

## What did 28 days of history buy?

The [27 station periods](issues.csv) span 13 issue dates at CM24, CM31 and TOL. Lower velocity error is better. The [full results](summary.csv) include variants with additional tides and all timing penalties. The four rows below separate the effect of extra history from the effect of adding N2 and Q1.

| Earlier history | Tidal frequencies | Average current error, m/s | Day 14, m/s | Missed flood turns out of 713 | Missed ebb turns out of 714 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 14 days | 5 | 0.1919 | 0.1785 | 66 | 32 |
| 28 days | 5 | 0.1592 | 0.1652 | 43 | 21 |
| 14 days | 7 | 0.1739 | 0.1521 | 43 | 18 |
| 28 days | 7 | 0.1365 | 0.1448 | 28 | 3 |

The last row reduced whole-period error in **27 of 27** and beat holding the last reading in all 26 where it was available. Its mean reduction was 0.0554 m/s. Resampling issue dates gave a central 95% range of 0.0422–0.0657 m/s for the reduction. Day 14 improved in 20 periods and worsened in seven, including five losses above 5%. See [each day](daily.csv) and the [missing observations](coverage.csv).

## Did it travel?

We kept the same forecast rule and estimated each station’s amplitudes from its own earlier measurements. The Hudson target dates had not been inspected when the test was set. Two Bay days overlap prior work. Read the [full comparisons](transfer-scores.csv) alongside the [coverage and clock checks](transfer-coverage.csv).

| Instrument | Earlier method, m/s | Longer lunar fit, m/s | Day 14 before → after, m/s | Missed turns before → after | False opposing samples before → after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hudson River entrance | 0.2607 | 0.1321 | 0.2384 → 0.1452 | 15 → 0 | 192 → 68 |
| Roe Island Channel | 0.1819 | 0.1277 | 0.2074 → 0.1225 | 7 → 4 | 113 → 134 |
| Carquinez Strait | 0.2736 | 0.1834 | 0.3087 → 0.1776 | 3 → 1 | 66 → 92 |
| Middle Point | 0.2007 | 0.1387 | 0.2330 → 0.1201 | 8 → 3 | 65 → 63 |

The improvement in full-period velocity remained at all four instruments when we changed sensor heading, dropped exposed bins or withheld the last day of history. The Hudson still covers only one forecast. Its longer five-frequency control was better on day 14 than the seven-frequency fit. Matching a turn means finding both layer reversals within the allowed window, not predicting the exact minute.

## Why keep testing?

At the 15-minute instruments the longer fit found 269 of 1,199 measured samples with the two layers moving in opposite directions. It raised 633 false alarms. Requiring multiple estimates to agree cut false alarms to 342 while also cutting detections to 148. An hour of earlier velocity history helped the six-minute stations but lost detections elsewhere. See the [15-minute](usgs-summary.csv) and [six-minute](noaa-summary.csv) results separately.

These forecasts are point estimates of current, independent of the solver's salt transport. No live configuration changed. See the [methods, replay instructions and uncertainty limits](reproduce.md) and [the earlier field measurements](../bay_bed_observed_20261229/README.md).
