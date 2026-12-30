# Does the polygon request use the vocabulary the provider publishes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/openet-wire-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The provider lists four options in lowercase where our request used mixed case. Sending the documented names removes the mismatch. We do not know whether the service actually rejected mixed case.

## Question

Can the area collector send the documented field values exactly without changing date, geometry, units, request count or stored readings?

## Method

Freeze the anonymous OpenAPI 3.3 polygon schema retrieved on 30 December. Capture the existing adapter body with a local transport and compare its categorical choices byte for byte to the public option lists. Reject a test that treats those lists as proof of runtime case sensitivity.

Compare a request using the published spellings on the same simulated data. Require no other changes to bodies or data, one call per sample, no secrets, no additional requests and full regression tests. Do not use any authenticated or live data endpoints.

## Measured

Out-of-vocabulary keys, values, request count, unit, date, geometry and stored readings.

## Results

The public API description at https://openet-api.org/openapi.json gave version 3.3 and options for the polygon request. The old spellings were Ensemble, ET, gridMET and JSON. The revised request matches all four published options. No other field changed.

Both transports made six local calls and stored the same twelve daily values in millimetres, including six zeros. The public response list contains 200 and 422. Neither that list nor this test explains the actual 404.

All 76 focused Python tests passed after adding the poll reporting checks. No key or metered data endpoint was used.

## Physics

A complete week requires seven days for all six boxes. These tests change neither the estimated depth nor the hydrology.

## Prediction

No live forecast error or actual provider recovery is established.

## Decision

Keep the documented option spellings locally. Look for real readings on the next normally scheduled request after deployment. Keep treating outstanding failures as unresolved.

## Limitations

The provider lists suggested values rather than strict enumerations. This cannot diagnose the real HTTP 404 or confirm successful delivery. No observations or held-out forecasts enter the check.

## Reproduction

With the baseline commit available in Git and the Python package on the import path, run python tools/validation/openet_wire_20261230/request.py. Compare output with comparison.json. The fixture uses no provider credential.

Run python -m pytest -q tools/validation/bay_openet_20261228/test_feed.py python/tests/test_openet*.py python/tests/test_fetch*.py python/tests/test_store.py python/tests/test_rain_melt.py python/tests/test_smap.py.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Compared the public contract, retained the original request replay and verified the revised form with the same store and local responses.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/openet-wire-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/openet-wire-20261230.json)
