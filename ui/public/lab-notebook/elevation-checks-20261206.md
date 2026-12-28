# Passive elevation checks: reverse gradients, missing ties and repaired satellite QC

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/elevation-checks-20261206.html) · Whole-system quality assessment · 2026-12-06 · completed

A shared datum/support validator and three-region passive experiment now expose unsupported height comparisons. SWOT ingestion retains quality, product and uncertainty metadata and retracts later bad revisions. No hydraulic or predictive gain is claimed.

## Question

Can external elevations constrain river and coastal physics without silently mixing datums, sampling support or quality?

## Method

Freeze the November 21–28 UTC window, three Sacramento gauges, six Meuse stations, four Columbia stations and three SWOT reaches before new downloads and gradient outcomes.

Capture retained observations read-only, acquire 13 provider replies, verify source hashes and pair exact native timestamps. Apply the same nominal-datum/signed-gradient contract in all regions.

Separate good-only from suspect/unchecked support; retain missing datum ties, missing path support and undefined covariance. No fitted offsets, assimilation or routing-law changes.

Independently review the shared implementation and add regressions for stale good values after bad revisions and invalid UTC support.

## Measured

Actual observation coverage and source quality; signed level differences and gradients where a mapped path is available.

SWOT product/pass/SWORD identities, source uncertainties, source CSV hashes and same-time retractions.

## Results

Columbia supplied 6,720 verified unflagged levels. St Helens–TEMCO and TEMCO–Skamokawa each have 1,680 nominal-gradient samples, including 529 and 531 negative gradients. These do not establish reversed discharge.

Meuse supplied 6,048 levels: 6,047 marked unchecked and one unknown-QC Grave reading, which is excluded. Secondary Steyl–Well and Grave–Lith views admit 1,008 and 1,007 samples; 49 Grave–Lith gradients are negative.

Astoria is over 5 km from the published mapped centreline; Eijsden projects onto an outer endpoint about 499 m away. Their gradients are refused rather than assigned clipped or straight-line distances.

Sacramento has 672 retained stage readings per gauge, but no verified historical common-datum tie. The five SWOT source rows contain two bad and three suspect passes: zero good-only passes in this fixed panel.

SWOT now pins RiverSP D and preserves actual SWORD 17c metadata, quality, uncertainty and raw CSV. Bad/fill revisions replace older values with gaps. Existing median-width output gains explicit quality counts and support labeling.

Final review repaired unknown-QC revisions and invalid datum-tie validity bounds. All 64 targeted native elevation, satellite and publisher tests pass; the original passive results reproduce unchanged.

## Physics

Improved measurement eligibility and provenance; signed gradients remain distinct from friction slope and velocity. No state adjustment or new hydraulic law.

## Prediction

No improved flow, salinity, flood extent or forecast skill is claimed. This is an observation/operator diagnostic.

## Decision

Retain the shared passive checks and ingestion repair. Keep datum transformations and state corrections gated on verified field ties and native model/observation operators.

## Limitations

Nominal datum names do not establish realization, epoch, tidal-system or total-error compatibility. Native averaging and error covariance remain unresolved.

Published centrelines are representative existing geometry, not new surveys; offsets, incomplete paths and geometry uncertainty are retained.

The satellite panel is small, contains no good-only passes and uses source SWORD 17c versus configured 17b centres. The existing 60-day width median is not pass-time validation.

Current stored observation versions are not historical as-issued inputs. Failed initial environment/capture attempts and their corrections are disclosed in the experiment README.

## Reproduction

Run tools/validation/elevation_checks/run.py with PYTHONPATH=python; it verifies the frozen plan, compact snapshot and 13 hashed provider replies.

Run python/tests/test_elevation.py and python/tests/test_swot.py. The retained compute receipt names the exact source hashes and capped execution environment.

## Record history

- 2026-12-06 · Completed capped compute experiment and independently reviewed source-QC/datum/support repair. No hydraulic default changed; publication follows main merge.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/elevation-checks-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/elevation-checks-20261206.json)
