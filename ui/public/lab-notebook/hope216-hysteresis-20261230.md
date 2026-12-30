# What if the shoreline remembers recent river levels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-hysteresis-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Nine complete federal stage histories suggest a delay, but only one of those images comes from 2023.

## Question

Do the preceding three days help distinguish draining water from newly inundated ground at the same station height?

## Method

Use USGS 11453000 approved instantaneous stage readings only, during the 72 hours up to each of the twenty existing Landsat dates. A quarter-hourly sequence must cover the window without gaps over 30 minutes, and the final station support must be within 30 minutes. Leave any unsupported image out of both paired arms, preserve the full earlier score separately and never bridge to a later image.

Use the established two-day response scale as an external hypothesis. Compare instantaneous height with a two-day exponential response initialized at the first available height, a fast-fill slow-drain response with the same recession time, its slow-fill fast-drain counterpart and the highest level in the window. Report a one-day response sensitivity. These are effective levels for placement only. Do not manufacture mass or count seepage or pumped discharge.

Freeze each response before scoring. Use the unchanged connected survey, scalar offset, earlier frequency-rank area curve and earlier connected spatial thresholds. Refit only on the other winters using the same transformed driver. Keep stage and picture time distinct. No parameter search or post-date water levels to infer the history. The standard optical-time interpolated stage is the contemporaneous boundary for all diagnostic arms.

Check exact constant-stage limits, monotonic bounds, timing, and asymmetry under a rising and falling pulse. Compare support, false water and misses by winter, including 2023 as a strictly forward year, the broad-flow control and both optical masks.

## Measured

Require lower errors than the matching instantaneous arm for each winter and the 2023 spectral check without greater high-flow error. Report effect direction where river stages nearly agree but mapped extents differ. A better shoreline alone cannot confirm a physical net exchange time.

## Results

Each of nine dates had 288 approved instantaneous observations over the preceding 72 hours. A service rate limit ended retrieval on the next case. Eleven missing windows remain absent in every federal comparison.

With the original bank calculation, a one-day response changed 7,976 missed classifications to 5,813. A maximum-over-three-days test with a fitted scalar offset changed 5,816 errors to 5,796. Both passed the internal split checks on this small subset.

The independent state archive test subsequently reversed the apparent gain for the one-day bank response.

## Physics

A delay may affect visible extent. The incomplete sample gives highly unequal seasonal support and cannot establish a physical response time.

## Prediction

The methods share a contemporary stage at the image time. This test concerns recent history and is not a forecast.

## Decision

Retain the early result as a screening study only. The separate state archive supplies the wider test.

## Limitations

A response time over an entire reach is not a measured field-drainage time. Missing channel volume, hysteresis, tides, seasonality and varying sensor accuracy may all affect the comparison. No held-out years or inferred operating decisions.

The one 2023 scene represents only a small part of the winter. The service limit is a real sampling restriction. No requests were retried to sidestep it.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:59:41.688457+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-hysteresis-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-hysteresis-20261230.json)
