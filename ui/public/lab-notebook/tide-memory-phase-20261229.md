# Does a misplaced tidal phase masquerade as salt moving upstream?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-phase-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Correcting the timing of the 25-hour comparison barely changed average salt error.

## Question

The older restoration compares the last observed 25 hours to the next predicted 25 hours. Would subtracting the older estimate at the actual observation times separate tidal timing from salt supply?

## Method

Evaluate the same basic astronomical tide fitted to the older week twice, at exact closing measurement times and at forecast times. Keep the original harmonic change, the five-day transition and the long control frozen. Replace only the level difference with one measured on paired closing timestamps. Compare a robust median and a deliberately displaced window another 25 hours ahead. Reuse the original drying and clipping bounds.

An independent alternative lets the latest tide carry the level. Remove the locally fitted product wave before centering on the closing mean residual and use it in place of the short component. Also test a transport limit in which only the level is adjusted at matched times, with no change to the old harmonic response. For another physical limit, retain the full matched offset while the longer estimate takes over, instead of decaying the offset twice.

Test the same five-day and fourteen-day matched samples, port and regional sites, open dates and calibration shifts as the transition experiment. Preserve the original forecast, hold, earlier model and sample counts. No fitting or selection on transfer outcomes.

## Measured

Require better full-period and five-day means than nominal and the displaced control on both calendar and recent starts. Check whether moving the offset has much effect beyond isolated stations.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

The original older tide projects a 25-hour block and compares it to the preceding block. Evaluating that tide at actual observation times instead changed mean full-window RMS from 290.85 to 290.86 and 426.91 to 426.94 µS/cm in the two transfer groups. Offsetting the tide a further 25 hours gave 290.87 and 426.83.

At Port Chicago on September 3, the exact timestamp version increased five-day RMS from 2,610.96 to 2,620.12. Across the two groups the largest changes to the inferred closing offset were 45.01 and 30.60 µS/cm.

The median of paired residuals yielded full-window errors of 291.19 and 427.63. Removing the wave correction entirely gave 293.03 and 429.49. Retaining the matched offset instead gave 294.15 and 430.26.

## Physics

Comparing two complete 25-hour periods already suppresses much of the tide. Better clock alignment alone does not restore the absent freshwater or salt supply.

## Prediction

The matched version failed the displaced-window comparison. Small changes cannot support a causal timing explanation.

## Decision

Do not change the model for this phase hypothesis. Preserve the timing contrast for future work with shorter or irregular records.

## Limitations

A time-aligned difference at one location can include real hydrology, instrument bias and tide error. It cannot identify a water parcel.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Do not change the model for this phase hypothesis. Preserve the timing contrast for future work with shorter or irregular records.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-phase-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-phase-20261229.json)
