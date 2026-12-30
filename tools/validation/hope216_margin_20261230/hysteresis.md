# What if the shoreline remembers recent river levels?

Registered 2026-12-30T15:59:41.688457+00:00 on the 2.1.5 research tree.

Do the preceding three days help distinguish draining water from newly inundated ground at the same station height?

Use USGS 11453000 approved instantaneous stage readings only, during the 72 hours up to each of the twenty existing Landsat dates. A quarter-hourly sequence must cover the window without gaps over 30 minutes, and the final station support must be within 30 minutes. Leave any unsupported image out of both paired arms, preserve the full earlier score separately and never bridge to a later image.

Use the established two-day response scale as an external hypothesis. Compare instantaneous height with a two-day exponential response initialized at the first available height, a fast-fill slow-drain response with the same recession time, its slow-fill fast-drain counterpart and the highest level in the window. Report a one-day response sensitivity. These are effective levels for placement only. Do not manufacture mass or count seepage or pumped discharge.

Freeze each response before scoring. Use the unchanged connected survey, scalar offset, earlier frequency-rank area curve and earlier connected spatial thresholds. Refit only on the other winters using the same transformed driver. Keep stage and picture time distinct. No parameter search or post-date water levels to infer the history. The standard optical-time interpolated stage is the contemporaneous boundary for all diagnostic arms.

Check exact constant-stage limits, monotonic bounds, timing, and asymmetry under a rising and falling pulse. Compare support, false water and misses by winter, including 2023 as a strictly forward year, the broad-flow control and both optical masks.

Require lower errors than the matching instantaneous arm for each winter and the 2023 spectral check without greater high-flow error. Report effect direction where river stages nearly agree but mapped extents differ. A better shoreline alone cannot confirm a physical net exchange time.

A response time over an entire reach is not a measured field-drainage time. Missing channel volume, hysteresis, tides, seasonality and varying sensor accuracy may all affect the comparison. No held-out years or inferred operating decisions.
