# Why did six Delta evapotranspiration lookups fail during the release?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-openet-availability-20261228.html) · Watershed observations · 2026-12-28 · completed

All six OpenET lookups failed. The common Delta sample week ends December 16, 2026. The service still advertises the requested polygon endpoint.

## Question

The routine 2.1.3 release checks exposed six pre-existing HTTP 404 responses for Delta OpenET samples. Can we distinguish a broken request from recent dates for which no daily result has been published?

## Method

Audit the existing adapter against the published OpenET request and response contract. Review only redacted service outcomes and existing data coverage. Compare complete, empty, missing-value and error responses in isolated fixture tests. Record the evidence for a changed endpoint or date policy before changing collection. Do not send credentials to any third party, run extra metered requests, or write to production or archived stores.

## Measured

Keep missing data missing. Never count an HTTP 404 as a measurement, a successful retrieval or confirmation that observations do not exist. Only select a repair if supported by the service contract and tests, with no alteration of stored readings or issue cutoffs. Stop at a diagnostic if evidence is ambiguous. No change to the release.

## Results

The first Delta series held 82 dates through December 17 and the other five held 81 through December 16. All started September 27.

Failure was already present before the 2.1.3 rollout. The schema lists no polygon 404 definition. Five isolated fixture tests passed.

## Physics

No observation supports assuming zero evapotranspiration or treating an earlier week as current.

## Prediction

An availability check alone cannot measure the effect on water or salt forecast skill.

## Decision

Keep existing data and leave the adapter unchanged pending an authenticated historical and recent comparison.

## Limitations

The trigger was already visible in the operational checks at the December 28 2026 release. Register this investigation before new analysis. Review existing history and public documentation only. No calibration, forecast verification, future input or protected holdout is required. A failure alone does not establish a change to river flow or salt prediction.

Only the public contract and existing service outcomes were available. No new account request or post-issue forecast correction.

## Reproduction

Run python -m pytest -q tools/validation/bay_openet_20261228/test_feed.py python/tests/test_openet.py.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the local compute server after the 2.1.3 checkpoint. Keep existing data and leave the adapter unchanged pending an authenticated historical and recent comparison.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-openet-availability-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-openet-availability-20261228.json)
