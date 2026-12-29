# Can a tide calculated from the Moon and Sun travel between estuaries?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-sky-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Adding a local friction response to the astronomical tide reduced current error at 13 of 14 instruments. The ebb turn was more than five minutes worse on average.

## Question

Do the recent Bay Point and Van Sickle velocity gains survive at independent instruments with six-minute sampling and twice as much training time?

## Method

Use the same first-order astronomy as the parallel layer study. Apply the separate lunar and solar daily and twice-daily responses to both observed layers. Test two shallow-water products of the combined forcing as the primary alternative to the seven-frequency reference. Compare a shared response, separate responses, products delayed by fitted local phase and the same local products with signed quadratic friction. Report the earlier and recent instrument cohorts separately.

## Measured

Score each instrument and their equal-weight average against holding steady, the seven-frequency forecast and its agreement correction. Keep presence and direction of opposing layers, false calls, both turn directions with 90-minute misses, week and day-14 RMS velocity. Require no losses above 5%, lower mean error and final-day error, no timing, hit or false-call losses and improvement over holding at all sites for further testing. Check full rank, conditioning and exact layer reconstruction. No promotion from these periods alone.

## Results

Seven harmonics gave 14.04 cm/s across 14 days. The shared solar and lunar response gave 20.87, separate responses 14.70 and the primary shallow-water product estimate 13.80. The latter caused one loss greater than 5%.

Local phase products and signed quadratic terms gave 11.92 cm/s and 11.16 on day 14. The ten more recent profiles improved from 13.83 to 11.60, including every site in that cohort. NYH1927 rose from 13.21 to 13.58.

The friction fit made 530 false calls rather than 847, but detected 476 rather than 497 opposing readings. Flood penalties fell from 19.36 to 15.99 minutes and ebb rose from 14.66 to 19.85.

## Physics

The astronomical driver carries between estuaries when each responds with its own phase. The fitted distortion terms matter more than replacing the clock alone.

## Prediction

Lower velocity error did not guarantee correct reversal timing or detection.

## Decision

Keep local stress for comparison with the original clock using similar nonlinear terms.

## Limitations

These are already-opened test periods with observations treated as available through launch. A fitted quadratic response does not identify a unique physical source of friction.

Use exactly the 14 NOAA primary profiles of the impedance study, at their recorded UTC times. Keep 28 days of prior observations and verify on the following 14 days. The sites span US estuaries, including the Bay and the Atlantic. These periods are now development data. Do not read new observations or use observed future flow to form the design. Fit once per issue using earlier measurements only. Treat astronomy as a deterministic driver known at issue. No salinity or DSM2 claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-sky-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-sky-20261229.json)
