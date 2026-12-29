# Why did six Delta evapotranspiration lookups fail during the release?

Registered December 28, 2026 UTC before evaluating this test.

The routine 2.1.3 release checks exposed six pre-existing HTTP 404 responses for Delta OpenET samples. Can we distinguish a broken request from recent dates for which no daily result has been published?

Audit the existing adapter against the published OpenET request and response contract. Review only redacted service outcomes and existing data coverage. Compare complete, empty, missing-value and error responses in isolated fixture tests. Record the evidence for a changed endpoint or date policy before changing collection. Do not send credentials to any third party, run extra metered requests, or write to production or archived stores.

Keep missing data missing. Never count an HTTP 404 as a measurement, a successful retrieval or confirmation that observations do not exist. Only select a repair if supported by the service contract and tests, with no alteration of stored readings or issue cutoffs. Stop at a diagnostic if evidence is ambiguous. No change to the release.

The trigger was already visible in the operational checks at the December 28 2026 release. Register this investigation before new analysis. Review existing history and public documentation only. No calibration, forecast verification, future input or protected holdout is required. A failure alone does not establish a change to river flow or salt prediction.
