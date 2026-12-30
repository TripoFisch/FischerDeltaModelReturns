# Can simulated tidal motion predict a gauge better than a fixed lunar cycle?

Registered 2026-12-30T17:58:27.154997+00:00.

At stations along tidal reaches, does advancing and retreating water displace the assumed twelve-hour temperature oscillation?

A fixed harmonic has no knowledge of reversing flows. The same flow can bring warmer water during one part of the tide than another. Test linear sensitivity to the simulated stage and current at a fixed thermometer. A competing treatment follows the recent displacement of flowing water along its reach.

Keep the rolling control, forecast water, all donors, lead and location rules of the paired study. Interpolate the two modeled 15-minute end flows by fixed station chainage. Convert to a section speed by modeled reach volume divided by length. Use anomalies from a one-day trailing mean for speed and water volume with no post-issue measurement. Fit level, slope, 24-hour cycle and these speed and volume anomalies to the preceding week of the sensor. Standardize each anomaly from finite pre-issue samples and bound later features to that pre-issue range. Replace both fast components with their fitted anomaly from the last observation. Competing variants replace stage with the integral of anomalous speed over a preceding quarter tidal period of approximately 3 h or omit speed and use volume alone. Keep at least 120 occupied prior hourly bins, full rank, maximum matrix condition 1000, and otherwise abstain to the unchanged rolling forecast. Preserve all clocks and report flow and illumination phases. Use the common decision rules including 2026 site transfer diagnostics.

See [shared controls and decision criteria](design.md).
