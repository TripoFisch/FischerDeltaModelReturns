# Will the finer shoreline transfer to a new set of overpasses?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-transfer-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The finer shoreline reduced reach mistakes by 7.45 percent on new images but raised the share of water it missed. The change failed the robustness test.

## Question

Will the same sensor-derived rules locate moderate floods and ordinary water in winters beyond the fitted data?

## Method

Primary candidate uses one vote from the original Landsat contact study in the half-unit, ten-metre minimum cut. Alternatives are the fine graph reverting to connected terrain above 100 cubic metres per second, the earlier area-limited rule and the measured-width ribbon. Keep the plain graph, spatial split, both contact-only routes, full coarse prior, instantaneous terrain, direct rating, clipped width, fixed mapped polygon and all preceding comparisons. Flag the discharge switch as descriptive. Do not switch to whichever candidate happens to win.

Verify all methods, plans and earlier receipts by digest before fetching any later satellite band. Train entirely on 2019 and earlier records. Preserve the 15 selected candidates, exact station inputs, earlier posed line and the same support criteria. Treat dates with less than 65 percent paired support, incomplete windows or data restrictions as unavailable. Do not substitute dates. Recheck original image footprints, primary and alternate spectral controls, delivered water class, four- and eight-face shore support and corresponding coarse labels.

Use each candidate as registered with the same 10 m reach and lower corridor. Include date-level counts of overpredicted and missed water and unweighted days won. Test removing the most favorable error gain. Compare the earlier contact rule directly, and report the stage shift of 0.12 m each way without changing flow. An independent rate test must cover eight days over two winters, with two moderate and two broad cases for a broad transfer claim.

## Measured

Require lower total error and larger overlap than terrain and static water, neither error rate higher than the channel width control and no high-flow deterioration on either optical measure for the reach and lower corridor. Require a gain against earlier contact persisting without the most favorable day on both measures and areas before any recommendation. The existing held records and release settings are untouched.

## Results

We froze the methods and sources at 17:16:24 UTC before opening later imagery. Thirteen dates passed coverage with 365,752 clear reach observations, including 100,876 labeled wet. The terrain control had 85,250 errors. The older contact rule had 38,057 and the new rule had 35,223.

In the reach, false water among dry samples fell from 7.89 to 6.31 percent. The missed share of wet samples rose from 17.02 to 18.35 percent. Overlap rose from 68.75 to 70.04 percent. The ordinary, moderate and broad groups improved by 625, 2,153 and 56 errors respectively.

The lower corridor improved from 789 to 651 errors on 10,323 samples. False wet fell from 6.57 to 4.53 percent and missed wet rose from 10.73 to 11.41 percent.

The alternative shortwave score improved from 31,056 to 30,472 reach errors but overlap fell. Omitting the strongest date left 23 more mistakes. Omitting the strongest near infrared date still saved 1,246. Neither stage shift of 0.12 m cleared all tests.

## Physics

The fine graph reduces excess water outside the channel. Its stronger dry classification can also remove genuinely wet margin. These opposite movements would be hidden by a single pooled score.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the transfer as evidence of partial improvement. Do not promote the primary method, substitute an alternate after seeing these dates or change live physics.

## Limitations

These are new satellite dates in an open historical period measured at the state gauge at overpass time. Calibration used old field and Landsat data. This assesses conditional shoreline placement rather than a forecasting model or a direct bathymetric survey.

Later imagery was unseen when the primary method was frozen, but the hydrologic periods overlap other studies. This measures visible water at supplied levels. It cannot establish calibrated discharge, storage or forecast skill.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:15:13.665949+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-transfer-20261230.json)
