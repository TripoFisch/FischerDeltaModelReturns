# When does the tide actually reverse?

**In Roe Island Channel, the lower water started flowing inland about 34 minutes before the upper water did. When the tide turned back toward the sea, the upper water started first, by about 17 minutes.** A model that advances both bottom reversals by a fixed amount gets the second turn wrong.

The evidence comes from historical [NOAA current surveys](https://opendap.co-ops.nos.noaa.gov/axis/webservices/surveycurrents/index.jsp) and an independent [USGS profile archive](https://doi.org/10.5066/P14QSDXY). We tested the timing of the currents, then tested whether earlier readings could predict the next fourteen days. **No production model, issued forecast or public score changed.** No direct competitor forecast appears in these experiments.

## Near the bed and higher in the water

Positive minutes mean the lower current turned first. Negative minutes mean the upper current turned first. Flood is the turn inland, ebb the turn seaward. All times are medians across eligible events. Parentheses give the number of matched reversals. Opposed means the two bands were moving in opposite directions at 2 cm/s or more in each. These are single profiles. They cannot establish total flow through a cross section.

| Instrument and 28-day period | Flood lead, minutes | Ebb lead, minutes | Opposed samples | M2 bottom lead |
|---|---:|---:|---:|---:|
| NOAA SFB1323 Roe Island Channel, Aug 2013 | **+33.6** (52) | **−17.0** (54) | 7.61% | +15.2 min |
| NOAA SFB1319 Carquinez Strait, Aug 2013 | **+26.3** (51) | +0.3 (48) | 4.02% | +10.9 min |
| NOAA SFB1324 Middle Point, Aug 2013 | **+33.1** (54) | −4.4 (53) | 3.54% | +8.6 min |
| NOAA NYH1927 Hudson River Entrance, Sep 2019 | **+104.0** (46) | **+12.7** (45) | 15.51% | +54.8 min |
| USGS CM24, Aug 2021 | **+27.3** (54) | −9.6 (54) | 7.12% | +14.1 min |
| USGS CM24, Jan 2022 | +11.5 (54) | **−27.0** (54) | 7.67% | −2.2 min |
| USGS CM24, Aug 2022 | **+39.0** (53) | −7.4 (53) | 7.11% | +14.7 min |
| USGS CM31, Jan 2022 | +10.5 (54) | +2.9 (54) | 3.05% | −1.0 min |
| USGS CM31, Aug 2022 | **+45.6** (53) | +6.6 (52) | 6.73% | +16.5 min |
| USGS TOL, Jan 2022 | +4.3 (51) | +1.1 (52) | 0.04% | −0.2 min |

Bold event values met the registered consistency test including sample timing, two ±10° direction perturbations, both coarser sampling offsets and averaging the column into halves. M2 here means the fitted lunar semidiurnal current alone. The [1988 west Carquinez observations](https://doi.org/10.3133/wri924064) reported an average M2 bottom lead of about 20 minutes. That is not a rule for individual slacks at other sites.

At Roe the lower band led in 52 of 52 matched flood turns, with 51 separations exceeding two six-minute sampling intervals. The upper led in 53 of 54 ebb turns, 44 by more than two intervals. The flood delay varied widely, with a middle 80% range of 24.7–93.7 minutes. There was at least one opposed sample within half an hour of 55 of 55 mean flood turns and 48 of 54 mean ebb turns. The depth-half comparison was smaller at +22.8 and −13.5 minutes. These differences matter when comparing a single sensor to a model layer.

A turn can match the column mean within 90 minutes at each depth while the two depths differ by more than 90 minutes. In the Hudson this selection leaves 46 of 54 flood and 45 of 54 ebb events. At CM31 in August 2022, the ebb sign even changed with the moving upper band. The fixed-band +6.6 minutes was shorter than a single sample. No definite ebb ordering is supported there.

The [NOAA results](slack.json) and [USGS results](independent.json) include direction, incidence, timing, sensitivity and both fortnight summaries. Of nine USGS station periods, CM31 had no August 2021 data. TOL covered only part of August 2021 and had no August 2022 data. Those periods did not meet support requirements.

## What if we know the mean current?

This conditional test measures the difficulty of reconstructing the two layers **given the measured mean at the same instant**. We fitted coefficients on August 1–14 at Roe and held them fixed on August 15–28.

| Two equal water layers at Roe | Velocity RMSE | Flood timing error | Ebb timing error |
|---|---:|---:|---:|
| Both follow the mean | 0.0819 m/s | 16.18 min | 6.63 min |
| Fixed harmonic lead | 0.0918 m/s | 7.79 min | 16.16 min |
| Speed and acceleration | 0.0694 m/s | 12.94 min | 9.87 min |
| Speed, acceleration and residual exchange | 0.0428 m/s | 6.39 min | 2.06 min |
| Recent speed history included | 0.0402 m/s | 5.01 min | 4.33 min |

The harmonic lead missed two flood pairs. Its timing figure uses only joint matches. The residual term kept all the matched turns at Roe. The [transfer results](exchange.json) show worse ebb estimates at Carquinez and in the Hudson. That term can absorb local pressure gradients, lateral sampling effects and other unmeasured processes. Its fitted value is not evidence that we measured any one of them.

The [nonlinear bed stress experiment](drag.json) then used local calibration, separate flow histories and a second comparison with May 2022 profiles. A simple quadratic drag with constant damping and an inferred exchange force reduced CM24 velocity error from 0.0899 to 0.0607 m/s and CM31 from 0.0843 to 0.0423 m/s. At CM31 the ebb timing error increased from 6.09 to 6.19 minutes. The difference is small compared with a 15-minute sample. The registered acceptance condition still failed. Of twelve supported profiles, the constant-forcing test met all requirements in seven, the zero-forcing test in one and the speed-dependent damping test in two.

## What if we have no future measurements?

The [first reconstruction](outlook.json) used the first fourteen days to predict currents for days fifteen through twenty-eight. Separate harmonic curves for the two layers reduced velocity error in all twelve supported station periods compared with the same frequencies averaged across the column. At CM24 in May, error fell from 0.2293 to 0.2157 m/s. At CM31 it fell from 0.1759 to 0.1598 m/s. Both sites lost additional paired turns. A better average speed estimate does not guarantee better reversal detection.

We then froze a [second test](lunar.json). It added two lunar frequencies, N2 and Q1. No revised parameter, frequency or row selection was chosen after opening the final June and September records. All four periods use 2022 data. The table compares the original five-frequency, two-layer forecast to this primary seven-frequency candidate.

| Final test | Layer RMSE, m/s | Flood error, min | Ebb error, min | Missed flood pairs | Missed ebb pairs |
|---|---:|---:|---:|---:|---:|
| CM24 June | 0.2767 → 0.2228 | 39.17 → 25.91 | 35.28 → 22.69 | 1 → 2 | 6 → 4 |
| CM24 September | 0.2051 → 0.2006 | 25.59 → 13.96 | 24.56 → 22.79 | 3 → 2 | 2 → 4 |
| CM31 June | 0.2075 → 0.1613 | 43.19 → 27.79 | 37.22 → 23.83 | 7 → 2 | 7 → 3 |
| CM31 September | 0.1477 → 0.1492 | 22.82 → 7.69 | 19.74 → 18.57 | 2 → 3 | 2 → 6 |
| Pooled | **0.2142 → 0.1858** | **32.56 → 18.77** | **29.22 → 21.99** | **13 → 9 of 103** | **17 → 17 of 105** |

The paired errors use 88 commonly matched flood and 82 ebb turns. Each observed pair had to be identified at both layers. The pooled RMS weights valid samples. The pooled timing error weights common matched events. Counting each missed pair as a 90-minute penalty changes flood error from 40.38 to 25.60 minutes and ebb from 40.40 to 35.23. The primary model identified 55 of 209 opposed samples versus 31 before, but false positives rose from 135 to 155.

**Only CM31 June passed all requirements.** A second lunar term hurt the September CM31 result. The exploratory N2-only estimate reduced error in all four windows and reached a pooled 0.1836 m/s. The experimental recent-speed response reached 0.1848 m/s, identified 66 of 209 opposed samples, produced 121 false alarms and missed 22 paired turns. Neither cleared every timing requirement. These alternatives need a new comparison on separate observations.

On timestamps with support for recurrence, the seven-frequency estimate beat both holding the last velocity and repeating the last two M2 cycles in all four final periods. Each record includes daily scores and matched baseline counts. The acquisition history does not establish which observations would have been available to a real forecaster on each issue date.

## Decision

Retain the evidence and the timing test. Make no operational change. The local estimate should next be checked against a modeled column current and independently measured salinity gradients, with enough vertical and lateral support to distinguish flow structure from sensor position. A separate untouched time period is needed for any change prompted by the lunar comparisons.

See [input documentation](inputs.json), [archive support](support.json), [replay and equations](reproduce.md), [audit code](quickcheck.py) and [audit output](checks.txt).
