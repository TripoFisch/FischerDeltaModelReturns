# Does adding signed friction to the old tide keep its better ebb timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-wave-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Averaging two tide calculations with local nonlinear terms reduced 14-day current error at every NOAA instrument. It still missed more opposing flows than the earlier agreement calculation.

## Question

The new response lost more than five minutes on ebb. Can the original frequencies retain timing while using the same nonlinear distortion?

## Method

From the earlier data form the seven harmonic fit and apply signed quadratic drag to the fitted scalar velocity and its oscillatory quadrature. Add those two predictors to the original fit. Separately add them to a fit with locally delayed diurnal times semidiurnal and semidiurnal squared products, including N2 and Q1 in their own bands. Fit both layers at once. Also compare an equal average of the two full forecasts with local products and drag under the two different clocks.

## Measured

Score each instrument and their equal-weight average against holding steady, the seven-frequency forecast and its agreement correction. Keep presence and direction of opposing layers, false calls, both turn directions with 90-minute misses, week and day-14 RMS velocity. Require no losses above 5%, lower mean error and final-day error, no timing, hit or false-call losses and improvement over holding at all sites for further testing. Check full rank, conditioning and exact layer reconstruction. No promotion from these periods alone.

## Results

The seven-frequency baseline scored 14.04 cm/s. Adding signed drag alone gave 11.49. Including local higher frequencies gave 11.03. Averaging the latter with the astronomical counterpart gave 10.42, a 25.7% reduction. Holding scored 91.27 on the same 14 issues.

Day 14 improved from 13.13 to 9.71 cm/s. Mean flood and ebb penalties improved from 19.36 and 14.66 to 14.75 and 14.30 minutes. The earlier agreement method scored 19.32 and 14.21.

The combination found 511 of 1,425 opposing readings, including 510 correctly oriented, with 529 false calls. The agreement method found 541 including 538 correctly oriented, with 727 false calls.

## Physics

Both clocks allow for tidal distortion at the receiving channel. Their remaining errors differ, making an equal average useful here.

## Prediction

The improvement was consistent across the instruments, with no error increase. Ebb timing and detection still fell short of the agreement control.

## Decision

Retain the two-clock forecast for independent checks, without changing the released solver.

## Limitations

The tests use archived measurement time. They do not establish delivery latency, salt movement, independent forecast skill or superiority to DSM2.

Use exactly the 14 NOAA primary profiles of the impedance study, at their recorded UTC times. Keep 28 days of prior observations and verify on the following 14 days. The sites span US estuaries, including the Bay and the Atlantic. These periods are now development data. Do not read new observations or use observed future flow to form the design. Fit once per issue using earlier measurements only. Treat astronomy as a deterministic driver known at issue. No salinity or DSM2 claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-wave-20261229.json)
