# Does resolving the tide help at gauges farther into the Delta?

Registered December 29, 2026 UTC before evaluation.

Freeport had a large reduction in point flow error. Can the same measurement approach work across rivers with very different tides?

Collect USGS Freeport, Verona and the eleven Delta net-flow sites in the current region configuration. For the existing six development dates use the last 21 days only. Predict the point observation from the last 25-hour mean plus the prior four-component tide, then with seven-day decay. Compare with the last 25-hour mean, last value, a repeated tidal day and the existing paired solver outputs at the four supported Delta gauges. Check the one-day and two-week results. Do not force a point correction back into the solver.

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.
