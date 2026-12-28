# Can an issued forecast supply the Willamette’s changing flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/willamette-issued-drivers-20261227.html) · River budgets and transport · 2026-12-27 · completed

Five of the six river gauges had matching flow forecasts. Newberg had no verified USGS identifier or forecast in the response.

## Question

Which river stations have an exact forecast match that Sturgeon can use before measurements arrive?

## Method

Check station identifiers, units and vintage. Exercise the existing adapter in isolation and reject unsupported inputs.

## Measured

Eligible discharge points, gaps, vintage and the first and last lead at each station. No scores on future observations.

## Results

Five of the six river gauges had matching flow forecasts. Newberg had no verified USGS identifier or forecast in the response.

Each supported site supplied 37 future points, about 220 hours of guidance. Both live and historical calls in isolated storage returned the expected published curves.

The 37 Bonneville predictions reported inflow. There were no matching forecast releases. Substituting inflow would lose the effect of reservoir operations.

## Physics

Salem and the South Yamhill are upstream of Newberg. The other three supported stations join farther down the river.

## Prediction

Station coverage and time checks establish input availability only.

## Decision

Use the two upstream curves in a separate historical experiment. Keep the adapter disabled on the public network.

## Limitations

The source sample is a single capture. A missing forecast here cannot establish that a provider never issues one.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Raw histories stay with their custodians.

## Record history

- 2026-12-27 · 27 December 2026 UTC. The protocol was recorded before inspecting outcomes for this question.
- 2026-12-27 · Results checked on 27 December UTC. Use the two upstream curves in a separate historical experiment. Keep the adapter disabled on the public network.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/willamette-issued-drivers-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/willamette-issued-drivers-20261227.json)
