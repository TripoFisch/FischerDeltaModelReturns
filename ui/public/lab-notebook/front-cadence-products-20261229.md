# Can the extra tides predict salt without a water simulation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-products-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Extra tidal terms helped in both years when fitted to two weeks of observations. The same change to a single week made 2017 worse.

## Question

Do the additional astronomical products improve the first five days and following nine at Bay–Delta gauges in other years?

## Method

Freeze the seven-day tide-only control and independent local estimates with the same daily and twice-daily lunar response plus solar contribution at 0.46 weight. Test additional terms for the product of the daily and twice-daily components, the square of the twice-daily component, and both together. Fit the tide after a simultaneous linear drift, extrapolate only oscillatory terms, restore the level from the last 25 hours of residuals, and never keep extrapolating the drift.

Retain the exact previous compact tied estimate with bounded residual, its held and 25-hour mean controls, a one-cycle midpoint projection and a wrong-direction test. Include a longer baseline fitted to 14 days as a different way to resolve the terms. Use equal station-issue weight. Require nonconstant training, at least 126 represented hours a week and a value within 3 hours of the cutoff. Reject underdetermined fits. Protect against implausible values by the existing 1 through 60,000 µS/cm bound.

Use the first day, first five days, week two, day 14 and full horizon. Retain per-site errors and counts. Inspect individual dates, Port Chicago and the 35 outside flagged sites. Withhold the launch sample, six hours and one day. Test 3% sensor gain shifts, a last reading disturbance of +30%, and alternate UTC conversion. Hold observations fixed while changing forecast inputs.

## Measured

Require lower full-window and first-five-day RMS by year compared with the same level estimator without products, evidence away from Port Chicago, and no concealed losses beyond 5%. Compare the last reading on the same station periods.

Stop on a digest, station, clock, unit or support mismatch. Preserve adverse changes, missing records and excluded gauges. Freeze controls and candidate formulas before looking at outcomes. No choice of a production method from these tests. There is no 2017–18 QUAL or Sturgeon hydraulic run available here. Keep all comparisons separate from the earlier 2026 conditional replays.

## Results

Across 282 starts, adding both interactions to a seven-day tide changed the mean fourteen-day RMS from 303.02 to 302.26 µS/cm. The error decreased at 151 starts but increased more than 5% at ten. The revised estimate beat holding at 173 starts versus 178 for the original fit.

The seven-day change hurt 2017 at five days, 97.94 to 99.75, and fourteen days, 125.36 to 126.83. In 2018 the corresponding numbers improved from 373.42 to 370.98 and 493.73 to 490.60. Outside the eight focal gauges the fortnight average rose from 285.92 to 286.11.

Using a fourteen-day fit on the 279 eligible starts changed the first five days from 226.45 to 223.98 and the fortnight from 304.41 to 302.42. Both years improved. This longer variant had 180 wins over the simpler fit, three losses above 5% and 175 wins over holding at fourteen days.

With the shorter fit, the cross term alone reached 301.96 and the square alone 303.39. Projecting the movement of both ends of the preceding tide onto the earlier bounded estimate scored 297.89 against 311.30, but 93 cases worsened more than 5%. Reversing that movement scored 340.47.

## Physics

A salt front crossing a sensor can distort a simple daily or twice-daily cycle. A longer fit allows more coverage of the changing tide. A fitted oscillation alone does not identify a physical channel process.

## Prediction

At Port Chicago, adding the terms to the direct seven-day fit lowered the first five days from 1,290.64 to 1,272.05 µS/cm. All five starts beat holding at five days, but the fortnight error of 2,324.72 exceeded holding at 2,183.82.

## Decision

Keep the longer fit as an independent control. The direct seven-day modification failed the by-year requirement. Keep the model unchanged.

## Limitations

Coefficients represent station response. The measured conductivity is affected by depth, drift and local mixing. The extra terms do not provide a mass or hydraulic forecast.

The base is 17a83e937d5fdd7b732e168197863c0315de07a4. Only the 2017 and 2018 CDEC spring and late summer conductivity archives are in scope. Use the April 1 and September 1 issue clocks and the same archive 14 days earlier, March 18 and August 18. The two target intervals meet without overlap. Use a fixed eight-hour shift from local labels to UTC and test one hour earlier as a convention check. Forecast quarter hours 1 through 1344. No other field windows, 2022 or 2023 sensors, protected data, outside requests or solver runs. All later weeks were used in other studies. The earlier weeks may have supplied history there. Treat the eight as calendar transfers for this method, not untouched observations.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the longer fit as an independent control. The direct seven-day modification failed the by-year requirement. Keep the model unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-products-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/front-cadence-products-20261229.json)
