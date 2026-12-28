# Regional repairs verified live; river-only hindcast regression caught

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/regional-release-verification-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

The main-only regional release passed 114 public checks across fresh Rhine and Columbia data, water masks and expanded basemaps. A separate nightly river-only hindcast failed on an inapplicable tidal mask; the narrow fix passed CI and was merged to main.

## Question

Did the reviewed region repairs reach the public site with coherent geometry, fields and map coverage, and did the normal runner cycle still complete?

## Method

Deploy exact merged main 48d8caff through the official runner, notebook and basemap scripts, preserving rollback and activation receipts.

Capture bounded public GETs and ranges; compare exact viewer bytes, installed model fingerprints, display assets, sea geometry, interface status, representative FDF headers and all three basemap extents.

Retain and correct two verifier assumptions without changing production data: direct JavaScript imports and named field descriptors.

Inspect the normal Rhine nightly log, reproduce its river-only mask failure in regression tests, and merge the independently reviewed fix only after all four CI jobs pass.

## Measured

114 checks, 50 GETs and 6502224 captured bytes on 6 December 2026 at 08:40:50–08:40:54 UTC; both regional indexes stayed unchanged during capture.

18 representative first/current/last-day flow and quality headers, nine PMTiles ranges and the actual 2013-node/3748-triangle Rhine sea geometry.

Separate public notebook/site verification: 195 checks and 183 exact hashes. Rollback retention verifies 15170 entries and 5308655220 file bytes.

## Results

The reviewed viewer, water masks, corrected Rhine sea and expanded basemaps are live. Unsupported Nieuwe Waterweg, Hartelkanaal and Western Scheldt interfaces remain explicitly degraded with no fabricated cuts.

Columbia retains the Cowlitz boundary-input marker and its expanded southern map coverage. The check does not establish additional modeled tributary coverage.

The Rhine nightly live publication succeeded before its river-only hindcast failed. PR 266 permits a valid, wholly inapplicable tidal mask to be omitted from a hindcast while retaining strict live and partial-target checks.

The fix passed 17 local mask tests, independent review and all four CI jobs including native end-to-end publication, and merged as fe628681. Its later deployment and nightly retry require their own receipt.

## Physics

This verifies delivery, geometry support and publication contracts. It changes no physical transport coefficients or hydraulic state.

## Prediction

No observed current, dye, salinity or forecast skill is scored by this release verification.

## Decision

Retain the main-only regional release and merged hindcast fix; preserve the unsupported Rhine joins and verify the next official deployment and nightly retry separately.

## Limitations

The full HTTP record belongs to main 48d8caff and its actual installed fingerprints; it is not a claim about every subsequent build.

FDF bodies were not decoded in the live check. PMTiles ranges are sampled; full archive hashes come from the official activation receipts.

No browser rendering or frame-rate check was available. Live delivery does not establish forecast accuracy or repair the three missing Rhine sea interfaces.

## Reproduction

Run python tools/validation/regional_release_verification/reproduce.py; it verifies package hashes and recomputes all 114 full checks offline.

For notebook-only downloads, follow README.md and arrange the 16 evidence files under evidence/. No native solver or network is required.

## Record history

- 2026-12-06 · Retained the main-only deployment receipts, all four HTTP verification attempts and the subsequent nightly hindcast failure. Added a portable offline replay of all 114 full checks. The separately reviewed regression fix merged in PR 266 after all CI jobs passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/regional-release-verification-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/regional-release-verification-20261206.json)
