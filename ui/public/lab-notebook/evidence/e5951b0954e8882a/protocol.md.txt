# Can readers reach the fish and weather experiments without affecting the nine forecasts?

Registered December 27, 2026 UTC before inspection or staging.
Compare production 2.1.1 at `cbefe667bea525a1cdcd551303cfdfd1941287a6`
and 338 notebook records against GitHub main at
`c0992092dba56e9cf40cfc0ba4414fa82eaa43da` and 377 records.
Keep the issue archive, station database and rollback intact. No
changes to the forecast settings, hydrodynamics or fishing rules.
Keep all trials outside the operational model. No new model release
or change to scorecard outcomes in this test.

## Delivery checks

* Confirm ancestry, source identity and all four GitHub checks before
  activation. Require unchanged forecast source, regional settings and
  contracts. Inspect any differences in tooling, reports and tests.
  Use the repository delivery path appropriate to the content. Prefer
  updating the notebook alone where the running application permits.
  Check free space before staging. Preserve app and runner rollback
  locations, published forecast data and all prior source versions.
* Verify the manifest and every file against the source commit. Check
  all 338 prior identifiers, results and public evidence paths. Where
  a file was superseded, keep the previous public asset available
  and match its original bytes to the archived version. Reconcile
  the [two documented import edits](../thermal_reproduction_20261227/README.md)
  explicitly. Investigate any other changes before continuing.
* Require successful Python, notebook, documentation, static viewer
  and link checks. For any runner switch also require a clean build,
  production tests, unchanged binaries and schedules, and verification
  of the live runner between computations. Stop on any unexplained
  difference, failed test or unsafe resource margin. Retest fixes
  within the same scope and record any setbacks.
* Verify on the public site that the current notebook manifest,
  entry pages and evidence load, old links continue to work and all
  nine region routes remain reachable. Check representative entries
  in a browser. Keep website reporting changes separate. These tests
  have no forecast lead or prediction metric and cannot establish
  accuracy. Do not inspect held-out outcomes.
