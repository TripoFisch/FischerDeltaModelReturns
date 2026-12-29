# Does the better geometry help when the salt correction increases?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-salt-gain-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

More weight on the meters adds two or three wins over holding steady. Two short-window losses return under the same instrument check.

## Question

A half-day penalty beat holding steady twice more yet lost two short windows under an instrument stress. Is it interacting with missed local transport?

## Method

Repeat within both changes on the same water. Apply half-strength penalty, monitor day and site sensitivity against the unmodified volume and lower-gain solutions. Repeat the verification-only clock and amplitude test. Keep the corresponding original parameter and initial residual as separate alternatives.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Compare the unmodified solution, changed geometry without extra data and matching salt solution without geometry. Check that constant controls keep input and output hashes and all earlier water flow guards. Add the two western marsh stations on available times and the recovered November panel as independent veto checks. Flag any changed transport geometry when reusing an earlier initialization vector. Withhold promotion if margins are sensitive to the reporting clock or gauge error.

## Results

At the lower penalty, the paired mean falls to 432.13 and 432.16 µS/cm. Wins over holding rise from 96 to 98 and 99 of 231 and excluded-site wins stay at 23 of 48. Day 14 stays at 113 of 220.

The two cases win 13 and 12 of 15 against DSM2 QUAL at the five closest sites. Over the first five days both win 12 of 15. Both win 16 of 21 over the broader full comparison.

Reducing verification readings by 3% brings back losses over 5% in August at Doughty Cut on days 1–2 and September at Grant Line Canal East on days 6–10. The largest are 7.02% and 7.03%. Neither geometry removes them.

## Physics

The short-window failures follow the trust assigned to the salt residual even when the flow pathways change.

## Prediction

Small overall gains remain sensitive to measurement scale. The stress result does not establish that either sensor is biased.

## Decision

Reject the higher-gain combinations. Do not discard unfavorable gauge windows.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-salt-gain-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-salt-gain-20261229.json)
