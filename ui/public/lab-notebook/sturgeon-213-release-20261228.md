# Can the 2.1.3 viewer keep all nine report cards and the existing forecast record intact?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-213-release-20261228.html) · Whole-system quality assessment · 2026-12-28 · completed

The 2.1.3 compatibility file retains all nine measured comparisons. All 639 earlier records matched their archived hashes.

## Question

Can we ship the tested Bay–Delta and regional repairs while preserving all nine measured reports, historical forecast identifiers and previous experiments?

## Method

Freeze the 2.1.2 comparison file, all existing experiment records and the supported regions. Confirm that the new compatibility file changes the release identifier alone. Verify release numbers, the branches retained in the production configuration and the supplied notebook sources. Keep the deployment receipts separate from scientific predictions.

## Measured

Require the nine regional comparisons and previous snapshots to survive without changed values. Record failures. Require build, source, viewer and service checks before retiring the previous deployment. No held-out or live forecast edits.

## Results

All five Rust packages, both Python declarations and the viewer declare 2.1.3. The nine region identifiers resolve to model configurations.

The new report has the same measured values as 2.1.2. Only the release field changed. The prior file still has SHA-256 ad8f91a1786e0c6658d4fb5b7bd6ee0cde64c71b2d56f4d5b534add669aa7f30.

All 639 prior experiment records matched the pre-release manifest. The seven new fork and salt studies before this check were part of that manifest. No failed hydraulic or marsh treatment was promoted.

## Physics

No new hydraulic or ecological parameter is selected by this release check.

## Prediction

Do not reassign older measurements to a new forecast. This test makes no new skill claim.

## Decision

Proceed with release verification. Require independent deployment and service checks. The GitHub release holds the final delivery results.

## Limitations

A successful installation cannot validate forecast skill. No new observed samples or biological outcomes enter this test.

## Reproduction

Run python tools/validation/release_213_20261228/compatibility.py WEBSITE from the 2.1.3 checkout against the corresponding built site. Run python -I tools/lab_notebook.py --check. These checks do not require private readings.

## Record history

- 2026-12-28 · Registered the compatibility checks before changing the release identifier.
- 2026-12-28 · The cross-repository comparison and historical record checks passed. No forecast was regraded.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-213-release-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sturgeon-213-release-20261228.json)
