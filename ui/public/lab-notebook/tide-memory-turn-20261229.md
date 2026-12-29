# Can a change in the salt range warn that the previous tide is obsolete?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-turn-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A change in local salinity direction helped on the November Port Chicago case but proved unreliable across the region.

## Question

Could prelaunch signs of spring flushing or late-summer salt return protect the forecast when a previous week's level becomes misleading?

## Method

Compare three physical hypotheses without calendar labels in the predictions. First, if the most recent 25-hour level differs from the older forecast by more than the recent tidal span or 3% of level or 5 µS/cm, whichever is greatest, suppress the short component in favor of the long control. Keep the recent and older components as independent bounds. Second, instead of switching components, re-center the recent component at the closing observed level by retaining its starting offset rather than letting the old level return. Third, compare the direction of the most recent and preceding 25-hour level shifts. If a change of direction is observed, prefer the longer tide. Check the opposite choice as a control.

Attempt a different approach based on repeated local tests. Recreate station predictions at one and two weeks before the launch. Compare their preceding seven-day errors on then-future data that are now entirely historical, requiring support in each interval. Reweight the two components by inverse squared error with the same floor as a 3% scale or 5 µS/cm. Test allowing the held value as a third component. Preserve nominal fade when the agreed control is unsupported.

Measure on the fixed calendars and include decisions at Port Chicago. Compare full period, first five, week two and final day on identical cases. Include losses and the fraction of decisions that actually changed. Check whether a station shift on the scale of an isolated gauge problem reverses the apparent gain.

## Measured

Require gains against nominal fade, both individual components and holding, in the separated calendar groups at five and fourteen days. Require evidence beyond one outlying coastal gauge. A threshold on gauge variation is a risk indicator and cannot prove channel transport.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

On November 19, the two most recent changes in 25-hour means at Port Chicago had different signs. Falling back to the longer estimate cut first-five-day RMS from 2,721.38 to 2,271.33 µS/cm. Across the wider 2026 five-day sample, the same rule increased mean error from 399.64 to 407.19.

Suppressing a shift larger than the recent range affected 32 of 106 historical transfer starts and 35 of 132 recent ones. It reduced full-window losses over 5% against the longer method from 37 to 17 and 36 to 16, while the regional means changed from 290.85 to 291.76 and 426.91 to 426.76.

Retaining the starting offset produced first-five-day errors of 150.06 and 403.97. Two historical validation weeks were available at 102 and 48 full-period starts. Inverse-error weighting of the two components gave 283.24 and 424.86 over the whole period, and 160.40 and 399.12 over five days. Letting a held level compete gave 294.38 and 427.27 over the full period.

## Physics

Short changes in direction can reflect a tidal imbalance, a shifting salt source, a storage release or a measurement issue. No one of these causes was identified from a station alone.

## Prediction

The range check limits the number of severe losses. No tested rule improved the original estimates on both criteria across calendars.

## Decision

Keep the range and direction checks as diagnostics. Do not make an automated switch based on the last two changes.

## Limitations

The earlier spring failure informed this question. These hypotheses refer to a shift of local conductivity. The mechanism could involve flow, mixing, timing or a change in measurement.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Keep the range and direction checks as diagnostics. Do not make an automated switch based on the last two changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-turn-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-turn-20261229.json)
