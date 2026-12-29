# Do channels disconnected from the analysis show gains from the physical edit?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-salt-station-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The distant channel edits have little effect at the two marsh gauges. Including their own measurements in the inverse reduces average error there about half a percent.

## Question

An improvement driven entirely by fitting the known stations would have little value for ungauged marsh habitat.

## Method

Repeat joint western and original analysis on both physical changes and register their independent gate and turnover effects at Sunrise Club and Cygnus. Keep native positions at 43 locations and both positions at the two extra gauges. Report withheld stations and held-value comparisons by lead. Check against documented sensor uncertainty. Use a fixed earlier adjoint rather than computing information from the scored period.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Compare the unmodified solution, changed geometry without extra data and matching salt solution without geometry. Check that constant controls keep input and output hashes and all earlier water flow guards. Add the two western marsh stations on available times and the recovered November panel as independent veto checks. Flag any changed transport geometry when reusing an earlier initialization vector. Withhold promotion if margins are sensitive to the reporting clock or gauge error.

## Results

Without the extra meters the two hydraulic edits move the western average from 4,030.96 to 4,030.35 and 4,030.45 µS/cm. Including both in the earlier inverse brings these to 4,008.17 and 4,008.26. The last day improves about 0.11% in relative terms.

Errors improve at 11 and 10 of the 12 western comparisons with local input. Both beat the last observation only 4 times. The separate broad panel keeps its 96 of 231 holding wins, including 23 of 48 at excluded sites.

Each combined inverse wins 12 of 15 against DSM2 on the closer set and 16 of 21 on the wider set. The worst verification losses remain below 3.8%.

## Physics

A startup adjustment can reach a measuring point without providing a lasting upstream salt supply. The two added sensors are withheld only from the original background, not from the joint analysis.

## Prediction

This method recovers very little of the western deficit. An average over earlier tides and a wider estimate of stored salt merit separate tests.

## Decision

Do not treat the two marsh sites as independent confirmation of a method using those measurements. Keep the replay as a control.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-salt-station-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-salt-station-20261229.json)
