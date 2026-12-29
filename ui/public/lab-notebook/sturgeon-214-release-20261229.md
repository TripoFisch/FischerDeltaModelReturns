# Does 2.1.4 preserve issued forecasts and their supporting evidence across all nine models?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-214-release-20261229.html) · Whole-system quality assessment · 2026-12-29 · completed

All nine regional comparisons matched the previous release. All 2,634 earlier studies kept their original records and evidence.

## Question

Can the nine forecast regions, their measured comparisons and all earlier scientific records be carried into the next release without regrading them?

## Method

Compare the packaged region identifiers, locks, bindings, application and workspace versions to the new patch number. Compare all nine scorecard records with the archived 2.1.3 release. Check every historical experiment record and the exact original evidence digests against an explicitly identified preceding notebook tree. Preserve the original bytes of historical scripts when working copies change.

Rehearse the map and report checks against the pre-release service without submitting edits. At release verify that each map advances the clock and shows particle motion. Check the three regional tools and the published forecast build against the deployment receipt. Keep operational checks in the release receipt.

## Measured

Require the same nine measured comparisons, with only the release identifier changed. Require no missing or altered prior records or supporting measurements. Any failed build or delivery check must be resolved and repeated before retiring the prior installation. No change to the held-out launches.

## Results

The five Rust workspace packages, both Python projects and the web viewer declare 2.1.4. The nine reported watersheds match the packaged region files.

The regional report cards retain the measured comparisons from 2.1.3. Only the release identifier changed. The archived file has SHA-256 ae2bbe9f03c9d59ab6dd543a2b8fabd5fcc69bf1aa65581d368677cb7bc35db2. The new file has SHA-256 8a01cb48e7ef85753e53f23014da2038cc0425cf9aac62d678179a02df5ba5d8.

All 2,491 records present at registration survived to the final science checkpoint. The 2,634 records there, including the additional 143, matched the candidate by file digest. Evidence retained its public addresses and bytes, including scripts archived before maintenance.

The final science checkpoint is c33471fdd674e58a669b4d2a607c249e605ff6e5. Its notebook manifest has SHA-256 2e4352cdcf8077d02637dd55466b5c8ee086d1a311f55664756cbaa4821e5d86. No experimental change was selected from the compatibility check.

## Physics

No hydraulic, salinity or ecological parameter may be selected from a build check.

## Prediction

This checks delivery and identity only. It does not score a new forecast.

## Decision

Proceed to separate installation and live checks. Retain the existing operational model and all previously issued forecasts. The release receipts record the deployment results.

## Limitations

Replaying a working forecast display does not establish its accuracy. The delivery checks may use an updated forecast cycle. Preserve the older issue identity for historical comparisons.

## Reproduction

Save ui/public/lab-notebook/manifest.json from the registration commit 91c11d00f5442a68cefbb9db9ae2d5b19077a6e7 and the final science checkpoint c33471fdd674e58a669b4d2a607c249e605ff6e5 as initial.json and checkpoint.json, preserving binary contents.

Use the tagged model source and the built tripofischwebpage checkout for the same release. Run python -I tools/validation/release_214_20261229/compatibility.py --initial initial.json --checkpoint checkpoint.json --website PATH_TO_WEBSITE and python -I tools/lab_notebook.py --check. The release verification receipt records the separate service checks.

## Record history

- 2026-12-29 · Registered the compatibility and forecast delivery checks before the patch increment.
- 2026-12-29 · Verified the release declarations, archived measurements, records and evidence against both checkpoints. Retained earlier operational settings.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-214-release-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sturgeon-214-release-20261229.json)
