# Is displayed precision enough to explain the network's channel-area misses?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-rounding-20261229.html) · Field survey identity · 2026-12-29 · completed

Displayed precision explains little of the large channel-area prediction error.

## Question

Rounding explains many apparent speed discrepancies. Does the same phenomenon put a useful lower bound on achievable hydraulic geometry error?

## Method

Build exact intervals in the source units from half of the displayed decimal step. At earlier-fit production estimates evaluate the closest possible area and width log error anywhere over the displayed discharge interval, including any breakpoint inside it. Compare against the unrounded known-flow point estimates with all matched 2023 and 2024 single-channel rows retained. Separately use a deliberately generous 5 percent interval around each quantity, report any infinite endpoints or zero crossings and never assign a manufacturer precision from these trials.

## Measured

Treat this as an optimistic componentwise lower bound only. Do not optimize accuracy by correcting original field values. Retain individual stations with unexplained effects and disclose unavailable joint consistency.

## Results

With the existing fit, 103 of 221 single-channel area errors in 2023 and 131 of 286 in 2024 exceed a factor of 1.10. Allowing half a displayed digit on flow and area leaves both counts unchanged.

The most favorable area log errors move from 0.2969 and 0.3617 to 0.2956 and 0.3604. Even a separate 5% allowance leaves 60 and 79 observations outside a factor of 1.10.

## Physics

The displayed digits differ from calibrated instrument bounds. The extrema are optimistic componentwise limits and need not occur together.

## Prediction

The fit discrepancies require explanations beyond numeric display precision. Unmeasured survey and hardware uncertainties remain.

## Decision

Retain the actual readings and pursue section geometry, offsets and hydraulic state. Never use a best-case adjustment as forecast evidence.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-rounding-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-rounding-20261229.json)
