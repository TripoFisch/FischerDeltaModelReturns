# Can a standalone solar and tide estimator reproduce the research calculation safely?

Registered 2026-12-30T18:17:41.450428+00:00.

Can a portable function reproduce all supported solar and tidal forecasts without access to a station list, verification records or implicit time corrections?

A postprocessor should require explicit hydraulic and meteorological units and clocks. It can compare the thermal environment at two limiting sensor exposures without selecting a site-specific rule. Missing support should either decline the estimate or return a labeled fallback.

Build a standalone NumPy research implementation accepting only pre-issue observed temperatures, the complete recent and forecast modeled solar, flow and wet geometry histories, thermal inputs, donor temperature tendencies and explicit source clocks. Keep the same equal physical components, 24-hour net cooling rule, velocity interpolation and rank and coverage checks from prior work. Enforce regular quarter hours, issue and model support, donor identity and exclusion, pre-issue weather release and optional thermometer receipts, and retain an explicit retrospective flag. Check all 94 site and launch combinations with fresh and four-hour cutoffs and source omissions against the frozen trajectories. Require identical fallback behavior on the tested panel, point differences below one millionth of a degree and negative controls for malformed clocks, later observations, altered unseen data and incomplete history. Passing means retrospective reproducibility only, never authorization for release.

See [shared controls and decision criteria](design.md).
