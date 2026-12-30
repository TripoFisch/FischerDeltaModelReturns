# Do clocks and instrument uncertainty erase the additional point results?

Registered 2026-12-30T16:54:00.208611+00:00.

Were the additional station inputs demonstrably in hand at issue, and are the reported improvements robust to ordinary delays and thermometer offsets?

A point forecast can depend critically on the first measured value while the modeled water evolves independently. The archives can distinguish observation times from recorded retrieval times. Alternative gauge offsets and reporting lags are sensitivities, not estimates of instrument quality.

Keep the prior thermdecay forecast without a formula change, selecting its full damping as registered primary. Inspect all additional stations on the same 40 station-start pairs and the six earlier stations on their actual support. Measure the latest archive retrieval at or before issue for accepted target measurements in the previous 24 hours. If absent, do not call these live forecasts. For the ten additional targets only, keep the separate routine donor forecasts unchanged and vary just the target measurement. Delay receipt one and four hours separately and take the most recent valid measured temperature from the preceding four hours at each delayed cutoff. Compare holding the same measurement, earlier model water and the unchanged fresh point forecast on the simultaneous subset. Confirm support and describe gaps. For a constant independent thermometer offset of either sign at every site and start, apply a simultaneous 0.1°C shift to that site's initialization, holding and measured verification values, leaving solver water and externally supplied peers fixed. Test worst sign for each paired skill difference. Do not claim this offset is a measured instrument guarantee. Require performance over both water and holding in the full and second-week mean at each delay, every omission and either sign. Report early leads and controls, including cases where holding wins. Donor and weather retrieval constraints remain independent of the target delays.

See [shared controls and decision criteria](design.md).
