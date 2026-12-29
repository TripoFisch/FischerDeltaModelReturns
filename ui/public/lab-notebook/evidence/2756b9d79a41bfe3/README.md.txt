# Delta evapotranspiration availability

December 28, 2026 UTC. [Investigation plan](delta-openet-availability-plan.md) · [OpenET API documentation](https://etdata.org/api/api-documentation/) · [Service schema](https://openet-api.org/openapi.json) · [Retained contract fields and digest](contract.json)

The 2.1.3 Bay refresh made 281 requests. The six Delta sample lookups for evapotranspiration returned HTTP 404. Earlier cycles had the same symptom. This is a missing input. The status alone does not tell us whether the cause is field coverage, data availability, account access or a service response change.

## What we could verify

We read counts and dates for the six existing daily series through a read-only connection. Each starts September 27, 2026. The first sample holds 82 daily values through December 17. The other five hold 81 through December 16. The common seven-day period therefore ends on December 16 inclusive. The soil summary can still show this older week under its existing 45-day rule. It cannot represent December 28 measurements.

The public OpenAPI schema listed the polygon endpoint and all required fields. The documentation uses mixed case for several choices while the schema lists lowercase options. Our fixture checks the names and compares option values without case sensitivity. This does not prove how the deployed service handles them. We found no documented meaning of a polygon 404 in that schema. We sent no metered requests.

## Reproduce the local checks

From the repository root run `python -m pytest -q tools/validation/bay_openet_20261228/test_feed.py python/tests/test_openet.py` with the project installed. Five tests passed. A genuine zero stays zero, a null observation creates no value, an empty list leaves the store unchanged, and a rejected request propagates the failure and leaves the next request's start unchanged. The summary uses the date of a complete week and drops expired data.

**Decision.** Keep reporting failed retrievals. Keep the last measured date visible. Do not interpret a 404 as zero water loss or move the request date past missing observations. Before changing the adapter, compare a known historical window and a recent window under identical service conditions and retain redacted response details. No conclusion about model skill or river discharge follows from this check.

