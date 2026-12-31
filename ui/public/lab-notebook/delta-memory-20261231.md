# How long should an observed conductivity departure persist?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-memory-20261231.html) · Forecast scoring · 2026-12-31 · completed

A measured hourly decay improved the later three-day median conductivity error from 25.46 to 16.59 µS/cm. It still missed the newest day against holding. None of the three local alternatives passed all checks.

## Question

Can a forecast choose the first tide’s response from prior station behavior and avoid the previous losses on high readings?

## Method

We tested a forecast weighted by the recent performance of earlier launches, a second which carries the measured hourly persistence after removing the tide, and a third which follows the five most similar past tidal states. Each uses only observations whose acquisition by the nominal launch can be reconstructed. Each returns to the earlier strict forecast by hour 50.

Across the conductivity and salinity series, 549 of 637 station starts supported prior-launch weighting, 637 supported the hourly calculation and 636 supported the historical analogues. Unsupported cases reverted to the strict tide and trend. Four synthetic tests checked future readings, sparse histories, persistent and alternating signals and return to the control. We reproduced 579 earlier aggregate groups and 2,129 station summaries.

## Measured

Conductivity errors in µS/cm and separate salinity errors in PSU, station-median RMSE, mean absolute error weighted by pairs, station win counts, common clocks and lower and upper tails.

## Results

For 23 conductivity stations and 12,887 full-run pairs, the median station root mean squared error for hourly persistence was 24.68 µS/cm against the earlier 25.13, issued Sturgeon at 79.76, DSM2 at 79.75 and holding at 46.68. It beat 18 of 23 stations against DSM2 and 17 against holding. The weighted absolute error fell from 137.65 to 133.03, but the exact-time median rose from 24.48 to 24.68.

Across the later 3,103 pairs at 23 stations the hourly estimate scored 16.59 against the earlier 25.46. On 788 newest-day matches at 21 stations, 33.14 improved slightly on 33.66 but still lost to holding at 28.91. All recent issues together gave 26.45 against holding at 19.58 despite 17 of 23 individual gains.

The five-state analogue cut the newest low-reading median from 40.07 to 28.34. Its overall newest median remained 30.02. Weighting earlier launches gave 35.55. No alternative beat holding on the two newest samples. Day 14 was unchanged.

## Physics

Residual memory can preserve a local departure from the tide without imposing a single decay time on every site. A held reading is still competitive during quiet periods. Even five similar tidal excursions do not identify the incoming concentration at a branch.

## Prediction

The hourly method shows an improvement worth following on new dates, but the exact-time and newest-period failures block adoption. Median station errors and wins by station need not rank the approaches in the same order.

## Decision

Reject these general adjustments. Preserve the original operating model and scheduled forward comparison. Examine why local memory changes during large freshwater shifts and require an additional independent period.

## Limitations

This is a repeated development test on overlapping windows. It inherits the published numerical inputs and does not certify each incoming weather or hydraulic data time. Some stations supply only one complete run.

The point estimates alter neither water nor salt balances. They do not authorize an inferred change to a physical transport coefficient.

## Reproduction

Follow README.md with the frozen output of the earlier arrival study, its original private data and the same verification code. The station receipt records support without releasing the readings.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject these general adjustments. Preserve the original operating model and scheduled forward comparison. Examine why local memory changes during large freshwater shifts and require an additional independent period.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-memory-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-memory-20261231.json)
