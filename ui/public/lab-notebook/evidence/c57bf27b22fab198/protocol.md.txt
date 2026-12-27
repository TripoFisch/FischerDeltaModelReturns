# Can we deliver the corrected water and habitat reports without changing the historical record?

Registered 27 December 2026 at 11:12 UTC before staging. This checks
delivery. It does not rescore predictions or test catch success.

The control is the 2.1.1 service at `65b30af961d2510f8bf8a4ffc2d13bc20105bfaf`,
with 284 notebook records. The candidate is the same release line at
`cbefe667bea525a1cdcd551303cfdfd1941287a6`, with 338 records.
Hold the main website and its search metadata fixed. Compare the exact
committed files. Use the three regional salinity corrections, the Golden
Horn runoff path and the fish habitat report decisions already made in
their own experiments. Leave the experimental river adapter unselected.
Keep the thermal and fish replays out of the operating forecast.

## Checks and stopping rules

* Confirm main ancestry, full source identity, clean build, Python
  regression checks, schedules, viewer and notebook manifests, and the
  four repository checks. Stop before activation on failure. Preserve
  rollback, existing applications, published forecasts and original data.
  Stage in isolation and keep sufficient storage for normal operations.
* Require unchanged model binaries and interface contracts. All region
  settings must match source. Only the Bosporus, Humboldt Bay and
  Mississippi–Atchafalaya tidal files may change. Require all 284 prior
  notebook records and their evidence to match the previous publication.
* Switch only between scheduled computations. Verify the runner and
  viewer together, and verify the public notebook independently. If
  a transfer or freshness check fails, diagnose it and retry the same
  bytes. Withhold a broken build or restore the previous version if a
  functional regression persists. Record any gaps.
* Check all nine public habitat reports in Chrome and Edge. Match each
  table to the corresponding published species and dates. Verify that
  the Bay reads Sturgeon's Delta product, that missing scores remain
  distinguishable from measured zeros and that protections and closures
  remain distinct. Check all nine regional reviews and their available
  daily forecast rows in both browsers. Missing measurements count as
  unknown. Record separately any regions with no report or no eligible
  table. Do not trigger a forecast to pass a check.

Use only the current publication at read time for delivery checks. Allow
for a new publication during the check by matching each report to its
cycle. Check the existing 1–14 day displays where available, without
reading protected prospective outcomes, fitting parameters, changing
any forecast history or comparing unmatched data. A working website
cannot establish better fish, weather or water predictions. A change in
newly generated fields must await its next scheduled issue. Record
build revisions, dates, counts and reproducible checks separately from
the candidate itself.
