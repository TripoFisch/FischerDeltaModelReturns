# Can recent prelaunch oscillations select their own physical description?

Registered 2026-12-30T18:09:36.658694+00:00.

Do a thermometer's preceding hours distinguish a tide with strong channel current from one where changing volume and heating are enough?

The solar and hydraulic response helped some gauges but the longitudinal velocity can become an inexact proxy for which bank reaches the sensor. A prior blind forecast of local oscillations can test whether that response is repeatable without examining post-issue temperatures.

Before each launch and thermometer cutoff, reserve the last 18 hours of eligible readings. Fit the fixed daily and lunar response, the solar and volume response and the full solar, volume and current response on the preceding data only, maintaining 120 prior occupied hours and the original solar and rank checks. Where all fits are supported and the reserved interval contains at least 12 hourly groups, compare their residual variances after removing only the mean discrepancy on those 18 hours. Use inverse variance as local forecast weights for the original full-history rolling, volume and joint forecasts. If an option matches exactly keep only exact matches. Otherwise retain the rolling forecast when support fails. Compare picking the sole best pre-issue option and the mean of the two physical methods regardless of prior performance. Record weights, timing and fallback. Evaluate all sites on the seven earlier dates and four-hour lags as in jointclock. Enforce the standard launch, site, omission, late, changes and uncertainty criteria separately at both clocks. No changes to the water computation.

See [shared controls and decision criteria](design.md).
