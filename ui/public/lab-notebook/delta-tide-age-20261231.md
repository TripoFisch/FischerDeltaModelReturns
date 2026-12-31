# What if the last salt reading is six hours and fifteen minutes old?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-age-20261231.html) · Forecast verification · 2026-12-31 · completed

Earlier verified readings gave Bacon Island 22 usable starts instead of two. Damping the slow concentration change lowered the 23-gauge conductivity error from 81.45 to 34.04 µS/cm in the historical test. Local losses and the latest marsh measurements blocked adoption.

## Question

Can earlier, verifiably available measurements extend a tide and salt forecast across two daily launches without importing later gauge data?

## Method

An inspection of receipt clocks found that the most recent earlier Bacon Island sample was often 6.25 hours old, just beyond the older six-hour rule. No stored acquisition time is changed. Use the same 24 forecast releases as delta-halfday-20261231 and verify all 23 conductivity records plus both marsh salinity records. Separately select the first paired publication per UTC half day from December 24 through 27 for a three-day check and December 28 through 29 for a next-day check. Keep overlapping issues separate. Do not replace a missing launch with another after seeing observations.

Freeze estimates without using the observation store. Use only stored histories proved acquired by the nominal issue, recovered from up to four earlier snapshots in the prior three days or the forecast’s own capture with a pre-issue acquisition. Do not accept a stale history beyond one 12.4206012-hour principal lunar semidiurnal period. Keep actual ages, earlier receipt evidence, at least 100 samples and the same harmonic rank, age span and independent-day checks as the baseline. Exclude unsupported histories from the conditional comparison. On the full scorecard population, use the actual Sturgeon forecast unchanged where a proposal is unsupported. Never insert a later measurement as an input. Publication and nominal time are distinct.

First test the strict local tide plus bounded slow model trend used previously, with the original six-hour cutoff. Test the same procedure out to one tidal period. Then damp the slow change by recent residual variance relative to the whole measured variance. Separately test the same anchored tide and slow model change in log concentration. This last form corresponds to multiplicative dilution, and requires positive inputs throughout. Compare the tide alone, a true hold at the last admissible pre-issue reading and both issued models. No site-specific fitting to subsequent outcomes. For a control failure keep the original outputs and explain it before proceeding.

Reproduce the public station and lead scores for each original forecast and each quantity. Report both full coverage and eligible-only subsets. Show support, typical station root mean square error, pooled absolute error, daily leads, exact-time matches and losses by station. Do not combine quantities. Require a proposal to beat both issued models on median and pooled absolute error for the full fortnight and on day 14. It must improve at Holland, Bacon and Dutch Slough and be within ten percent of the original at every station, beat the matched last reading on the eligible subset including later forecasts, and hold up on the newer starts. Compare six and twelve-hour methods on additional starts separately. This historical study cannot substitute for an independent locked forecast or authorize changing mass transport.

## Measured

Conductivity and marsh salinity on identical publication, target and observation clocks. Verify the original issued and DSM2 results before interpreting any proposals.

Number of starts supported by each age rule, missing histories, fallback counts, and paired scores for each gauge and quantity.

## Results

All 350 original station-day pairs of scores and 56,418 comparisons reproduced before scoring the alternatives. The six-hour cutoff supported 283 of 552 conductivity starts. Going back one principal lunar tide supported 483. Of the remaining 69, 46 had too little evidence and 23 were too old. They retained the original forecast. Salinity support rose from 42 to 44 of 48 starts.

The full-period conductivity median was 81.45 µS/cm as issued and 82.41 for DSM2. The original six-hour trial gave 80.56. The longer clock gave 34.42, damped change 34.04, log concentration 40.43 and tide alone 47.12. Damping beat DSM2 at 18 of 23 sites for the whole period and 17 on day 14. Its day 14 median was 40.88 versus 135.18 issued and 133.63 for DSM2. At exact target times the full-period medians were 29.63, 54.02 and 56.05 respectively.

At Holland Cut the full-period error fell from 88.34 to 38.24 µS/cm against DSM2 at 84.51. At Bacon Island it fell from 99.42 to 27.34 against 92.71. At Dutch Slough it fell from 216.05 to 82.12 against 204.62. Among 18,841 comparisons with the last confirmed reading older than six hours, damping gave a median of 25.14 versus 45.26 for holding and 81.47 for the issued forecast.

On matched conductivity starts, damping beat holding at 16 of 23 gauges over fourteen days. The median fell from 44.65 to 28.78. The latest one-day comparison improved from 33.18 to 30.71. However, the whole fortnight worsened from 9.32 to 11.47 at Georgiana Slough and 10.18 to 11.59 on the Sacramento above the diversion. Later starts also showed larger local losses at Antioch, False River, Grant Line and First Mallard.

Marsh salinity fell from 2.73 to 0.85 PSU on the full sample against DSM2 at 2.76. The latest 192 pairs reversed the advantage over holding. The trial gave 0.51 PSU, holding gave 0.45 and the actual issue gave 0.68. All methods missed at least one safeguard. Three focused tests passed.

## Physics

The difference between an absent measurement and one known six hours and fifteen minutes ago matters. This is a station prediction based on a measured starting level and a bounded model change. It cannot repair an erroneous salt flux or prove storage closure.

## Prediction

The positive 14-day result holds with matched clocks and issued fallbacks, but both site-level and later-period risks are real. The calculation used historical releases and is not a score for a new live model.

## Decision

Keep this candidate out of the public forecast. Lock a prospective test with earlier gauge captures and investigate smaller low-conductivity and recent marsh errors without altering any published result.

## Limitations

The completed retrospective period and its biases have been examined. The later periods have also appeared in separate studies. The purpose is to measure portability across dates and availability, not to certify independent skill.

The model trajectory is the actual published trajectory and can include upstream information not known at its nominal clock. The stricter input rule applies to the additional local station adjustment.

## Reproduction

Run the sealed forecast and verification commands in README.md. Read stations.csv for site outcomes and summary.csv for all fourteen daily leads and coverage subsets.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep this candidate out of the public forecast. Lock a prospective test with earlier gauge captures and investigate smaller low-conductivity and recent marsh errors without altering any published result.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-age-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-age-20261231.json)
