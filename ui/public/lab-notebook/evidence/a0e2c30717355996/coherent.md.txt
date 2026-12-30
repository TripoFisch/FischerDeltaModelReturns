# Can a basin-wide temperature change improve a local forecast?

Registered 2026-12-30T15:23:09.669795+00:00.

If neighboring channels experience shared heating, should a thermometer retain its local cycle but follow some of the slower change predicted elsewhere?

Air, wind and sunlight can affect many reaches together. Where pre-issue daily changes track one another, forecasts that diverge too quickly may overweight local water renewal. This is a thermal-mode diagnostic and does not claim the channels share identical water.

The previous temperature experiments mixed observed early changes at other thermometers over horizons below a day. Instead, use other sites' complete archived point forecasts to estimate a common change over almost two weeks. The candidate has no site names, calendar coefficients, knowledge of future coverage or post-issue observations. Keep at least three other measured sites with a prior value within one hour and at least 80 acceptable values in the 25 hours up to issue. If the target cannot be paired do not infer a score. Keep the prior point estimate unchanged whenever the history is inadequate.

Separate each available forecast into the slow component by a centred 25-hour mean with endpoint extension of the nearest full window and the faster departure. Subtract each site's first smoothed value. Use the median of the other sites' slow changes as the common trajectory. Retain the target's faster departure exactly. Make no adjustment in the first complete day. Then apply a one-day exponential exchange toward the trajectory difference. This prevents an immediate change of water at forecast issue.

Primary. Multiply the exchange by the square of the positive part of the cosine similarity between the target's 24-hour changes during the prior week and the simultaneous median change at the other sites. Require at least 400 paired quarter hours with three other gauges. A zero norm has zero weight. Restore the unadjusted forecast if support is inadequate.

Alternatives. Apply one half of that exchange without reference to historical coherence. Use all of the exchange without any pre-attendance weighting. Or compute the median using peer changes multiplied by each peer's prior equivalent depth divided by the target depth, as if the shared force acted equally per unit area. In this last case apply the same coherence weight as the primary.

Apply the shared controls and thresholds. Also record cases without a usable history. Compare doubled clock sensitivity by repeating the primary with one-hour-old measurement histories for the coherence calculation only. The control forecasts themselves are frozen and may use fresher initial data. No primary substitution or physical connectivity claim.

See [shared controls and decision criteria](design.md).
