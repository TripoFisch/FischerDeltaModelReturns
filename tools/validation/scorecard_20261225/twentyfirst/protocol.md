# Lower Atchafalaya decision rule

Compare to the released network at `a614481dee6df596e47a8cbd46e0e7be767c4df4`.
Keep Simmesport inflow, Amerada Pass tide, time step, storage, bank paths,
confluences, gauge assignment and all control settings fixed. Both outlets
must remain freely reversible. Neither outlet discharge nor local water level
can force the model.

* Estimate the gauge sections from matched field visits in 2015–21. Check
  cross-sectional area on 2022–25 visits. Screen spatial tapers and, if
  needed, effective resistance on January, April, July and October 2024.
  Freeze a single choice before opening the 2025 and 2026 scores.
* Start on day 5 UTC (first available boundary time if later that day).
  Score days 13 through 26. Require 75% coverage on simultaneous quarter-hour
  discharge times. Score the daily Wax share as 100 times summed Wax flow
  divided by summed combined flow on at least 72 common readings per UTC
  day, for positive daily net flow. Report signed errors and RMSE. Also
  compare water surface at each gauge to measured stage on its own clock,
  adding the published gauge zero in NAVD88.
* Test the same months in 2025 and 2026, reporting exclusions and individual
  regressions. Repeat the three previously inspected December 2026 weeks
  on the full network as a separate regression check. These are historical
  hydraulic replays, not forecasts issued in advance.
* Promote only with lower pooled RMSE for **both** outlet flows and daily
  share on the later seasons and again on the pooled December checks,
  lower held-out area error at each gauge, no more than 5% higher combined
  flow RMSE in either set and no more than 5 cm higher pooled seasonal
  stage RMSE at either gauge. Require at least four later seasonal blocks,
  including spring and autumn, finite solutions and junction continuity.
  Pool squared residuals by sample, never average window RMSEs.
* Stress the full network against May 2011 daily means. Check the split
  separately before and from May 14 (Morganza diversion not imposed).
  Require no worse May share RMSE on non-estimated pairs and unchanged
  main-stem flood results. Report sensitivity to estimated days. Do not
  call this an independent reconstruction of the flood hydrograph.
