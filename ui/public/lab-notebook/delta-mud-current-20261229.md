# Could antecedent downstream residuals explain the weekly signal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-current-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Cygnus is already too fresh before issue and remains too fresh during both flow directions. A different bias appears at Sunrise.

## Question

SNC and CYG drain into different water. Is a local additive error a reasonable approximation when both can see 522 after a few days?

## Method

Compare observed and simulated 25 h rolling residuals and signed advective supply for each mapped portal during prelaunch and scored windows separately. Test the sign of transport along the mapped path. Revisit successive ebb, flood, and daily bias. Retain the day 1/3/7/14 inverse comparison but do not apply any information from it as forecast inputs.

## Measured

Require common times and known channel signs. Do not translate a flow bias into added concentration absent a distinct tracer budget. Diagnostic only.

## Results

The 36 earlier 25-hour blocks average −5,376 µS/cm for Cygnus and −1,387 for Sunrise. The 78 scored blocks average −5,031 and −1,627 respectively. Excluding the first two days does not remove the deficits.

At the first end of channel 474 the positive-direction minus negative-direction residual at Cygnus is −534 µS/cm before issue and −678 afterwards. At channel 476 and Sunrise it changes from +389 to −39. Using the second end leaves the same directional contrast.

Twenty-five-hour moving means show varying signs from date to date. For flow at the first end of 474 and conductivity error at Cygnus, the median scored correlation is −0.03 with a range of −0.21 to +0.25. The same comparison at 476 and Sunrise spans −0.30 to +0.11.

## Physics

Correcting a concentration offset alone cannot explain the persistent phase contrast at Cygnus. Flow magnitude at the local port offers little consistent day-to-day guidance.

## Prediction

Neither direction nor a simple discharge change predicts the missing salt reliably.

## Decision

Use both time scales and test the inventory in connected reaches. Keep both observation maps and the independent day-specific origin weights.

## Limitations

Modeled flows have known endpoint signs. The two western conductivity gauges do not measure the full flux through either portal.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-current-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-current-20261229.json)
