# Can the last few tides tell us when to trust the salt forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-trust-20261231.html) · Forecast verification · 2026-12-31 · completed

A local estimate beat DSM2 at 22 of 23 conductivity records over the full fortnight. It still missed a sustained rise at two stations and worsened several shorter forecasts. No alternative passed every check.

## Question

Can a changing tidal amplitude protect Delta gauges where a fixed local tide or the full slow trend lost skill?

## Method

Use the same launch list, history clock and support as delta-tide-age-20261231. Retain both original forecasts, strict six-hour revision, damped salt forecast and holding on eligible starts. No histories after nominal issue, no measured outcomes used for construction, no station constants and no looking at the competitor to generate candidates. Seal full trajectories and verify all frozen reference values before opening the verifying store. Use the issued trajectory on unsupported starts. These dates have been examined before.

Test three alternatives and their combination. First fit the local tidal amplitude, without changing phase. Subtract separate medians of observations and harmonic predictions in each of the last six consecutive 25-hour blocks. Keep blocks with at least half a day of span and 12 samples. Estimate a nonnegative multiplier for the oscillation by least squares, bounded above by two, with shrinkage to one equivalent to a block of harmonic energy. Keep the multiplier at one with fewer than three supported blocks. Center the modified oscillation using the latest 25-hour median after subtracting it. Add the earlier damped slow change. This allows a weak tide after a freshwater pulse without imposing a permanent amplitude reduction.

Second, test whether a rapid change in the numerical forecast is consistent with the swings of the latest measured background. With three or more retained blocks cap the damped slow displacement at the median absolute change between consecutive available block levels divided by the square root of their separation in tidal days, times the square root of the elapsed time in tidal days. Block level is the median after removing the original tide. Preserve the sign. This random-walk envelope is a deliberately risky assumption for a sustained salt front. Third, apply a continuous trust weight. Compare the first 25 hours of issued values to the unmodified shifted harmonic level on those same targets. Weight the damped estimate by the mean squared disagreement divided by that disagreement plus the mean squared unexplained variation in the pre-issue blocks, with residuals measured about each block level. Return to issued values when agreement is exact or the test cannot be made. For the combined test use the adjusted amplitude for both the trust and displacement calculations. No fitted weight uses a future observation.

On exact matched times and on all comparison targets report the full fortnight and the separate December 24–27 three-day and December 28–29 next-day checks. Report full day 14, holding and older starts separately. Reproduce the full 350 station-day comparisons to both issued forecasts. Compare median station RMSE and pooled MAE separately for conductivity and salinity. Require lower errors in both metrics than each original and, on supported launches, holding for all three primary checks and day 14. Require no station worse by more than 10% in these panels relative to issued and improvement over issued on all three focus records at Bacon Island, Holland Cut and Dutch Slough for the fortnight. Require no increase in either metric over the prior damped estimate on the same four whole panels. Report exact-time sensitivity and all failures. Passing warrants only a test on fresh dates.

## Measured

Time and age of the latest admissible observations

Error by gauge, salt quantity, displacement treatment, date and lead day

Dependence on receiving a measurement within the previous tidal period

## Results

All 875 launch and gauge combinations passed the original trajectory and clock checks. Both published models reproduced all 56,418 paired readings in the 350 primary station-day checks. Each of the four new methods failed at least one requirement in each salt quantity.

Over the full fortnight the combined conductivity estimate had median station error 38.24 µS/cm, compared with 81.45 from the issued forecast and 82.41 from DSM2. Its pooled absolute error was 144.43 against 401.87 and 403.38. The prior damped method had lower median error at 34.04 but higher absolute error at 148.94. At exact times the combined median was 33.38 against 54.02 and 56.05.

Limiting the trend brought GSS from 11.47 to 8.58 µS/cm and SDC from 11.59 to 9.28 relative to damping alone. Combining the changes raised day-14 error at MDM from 22.49 to 46.89 and at VCU from 17.91 to 52.56. The combined estimate also missed the three-day check at Antioch and the next-day check at ANH, FAL and GLC by more than 10% relative to issued.

Changing only the amplitude lowered the median error on starts with readings older than six hours from 25.14 to 22.54 µS/cm. At Bacon Island full error fell from 27.34 to 27.08 and at Holland Cut from 38.24 to 35.63. Dutch Slough rose from 82.12 to 82.43.

At the two marsh gauges the best new next-day median was 0.48 PSU. Holding still won at 0.45. The combined estimate over the full fortnight had 0.87 PSU error against 2.73 issued and 2.76 from DSM2.

## Physics

A small day-to-day range helps bound drift at some upstream sites but can cut off the response to a persistent change in incoming water. A common phase and a simple cap on concentration change cannot reconstruct branch exchanges or prove why those readings moved.

## Prediction

The combined method won most full conductivity comparisons with DSM2. Its day-14 and recent errors prevent recommending the method. All windows were used in earlier investigations, so the result is exploratory.

## Decision

Keep all four alternatives out of the public forecast. Test a persistent transport signal separately from a change in tidal amplitude using new launches.

## Limitations

Retrospective predictions on dates inspected previously. A later publication can include numerical forcing that was unavailable at the nominal start.

A station correction tells us nothing conclusive about the mass balance of a channel. Overlapping forecasts are not independent.

## Reproduction

Use the frozen delta-tide-age-20261231 forecasts and the original December 31 00 UTC ledger and verification inputs. Follow README.md, including the three clock and numerical tests.

Check seal.json, the all and eligible views in summary.csv, individual signed station errors in stations.csv and all eight rows in checks.csv.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep all four alternatives out of the public forecast. Test a persistent transport signal separately from a change in tidal amplitude using new launches.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-trust-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-trust-20261231.json)
