# Where can we check water temperatures and salt on the Louisiana network?

27 December UTC at `11c863166e44e9f8962b2b91627f192134bc7b5d`. Screen the [model network](../../../regions/mississippi-atchafalaya/tidal.toml)
for direct measurements. Finding warm or salty water on another part
of the coast cannot validate a channel. This is a source and coverage
check only. No rating, forecast score, inferred catch or adjustment.

Check public USGS continuous series within the published bounding
box for water temperature (00010), practical salinity (90860) and
specific conductance (00095). Keep conductance separate. Check also
the NOAA CO-OPS stage boundary sites and any USGS gauges already
assigned a model role. Require the same waterway, a distance of at
most 1 km to the [modeled line](../../../regions/mississippi-atchafalaya/tidal.json)
and a straight connection over water in the regional display mask.
Flag near misses and depth ambiguity. An unverified match can support
a standalone station study only. Preserve missing source replies.

For eligible sites inventory hourly observations in January and
July 2024, January and July 2025 and December 1–25, 2026. Use exact
UTC hours, unique timestamps, finite readings, no imputation or
interpolation. Require unqualified approved or provisional USGS
observations, or clear CO-OPS flags. Count temperature only in °C.
Do not treat salinity inferred from discharge, conductance or model
boundary settings as measured salt. Check retained samples are at
the stated sensor and report any concurrent location or depth
ambiguity. For a standalone temperature trial require 80% of hours
in one winter and one summer, plus 80% in December. To support both
habitat fields require the same thresholds on paired observations.
If several sensors pass, prioritize non-boundary sites with the
most paired hours, then the most temperature hours. Register any
forecast study separately. A match implies neither accuracy nor
salinity or fish validation. No 2026 fish data.
