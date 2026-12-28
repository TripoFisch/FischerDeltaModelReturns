# A missing measured Sutter boundary explains part of the Sacramento deficit

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-boundary-attribution-20261204.html) · River budgets and transport · 2026-12-04 · completed

Adding measured Butte Slough water to an expanded control volume explains 20.7% of the remaining November transfer deficit, while worsening one April pulse balance. Approximately 69.54 m3/s remains unexplained in November.

## Question

Does an omitted, independently measured boundary explain the upper Sacramento water deficit before we change travel or storage coefficients?

## Method

Freeze original, Colusa/Big Notch and expanded Butte Slough cases before retrieving new numeric observations; preserve raw public CDEC bytes and receipts.

Audit station topology, units, year-round PST timestamps, sentinel values, quality flags and signed flows. Require identical valid intervals for every case.

Compare five already examined windows. Report 0/6/12/24/48/72-hour source translations only as separate window-edge sensitivity, not fitted travel times.

This notebook entry is a retrospective write-up; the underlying acquisition and analysis plan was frozen before the new numeric observations.

## Measured

Signed inflow-minus-outflow residual, covered hours, added measured volume, arithmetic ledger closure, source-edge sensitivity and stage availability.

## Results

After Colusa/Big Notch accounting, adding Butte Slough changed upper residuals from -35.11 to -22.67 m3/s for April initialization, +8.65 to +21.96 for the April release pulse, and -56.12 to -36.55 for the April storm.

Full November changed from -78.16 to -60.79 m3/s. November transfer changed from -87.69 to -69.54, an 18.15 m3/s improvement or 20.7% of the prior remaining deficit.

Coverage remained 68.25/72, 186/240, 123/144, 303/336 and 246/264 hours respectively. Butte Slough lost no additional intervals.

The November transfer deficit still represents 61.59 million m3 on the 246 covered hours. The lower reach is unchanged by this expanded upper boundary.

Added-volume identity errors were below 7.5e-9 m3 and internal Verona cancellation below 3.0e-8 m3. Arithmetic closure is not physical closure of the real system.

The source-delay grid changed November transfer input volume by at most 0.777 million m3, only 0.82 m3/s over its separate 264-hour source window. Tisdale supplied zero valid discharge rows, not measured zero flow.

Thirteen focused tests passed locally and on the compute server.

## Physics

The expanded ledger includes Sutter conveyance with Butte Slough near Meridian as an upstream boundary. It avoids double counting its upstream drainage and keeps unresolved Sutter storage, Tisdale exchange, pumping and Cross Canal flow explicit.

## Prediction

This measures attribution of observed water volumes, not prediction skill. Butte Slough is not an observed outlet hydrograph and is not injected instantaneously into a Verona forecast.

## Decision

Retain the boundary-accounting correction and its April regression. Investigate independently forced runoff and storage for the remaining deficit; do not fit a residual inflow or infer it from Verona.

## Limitations

Butte Slough lies at least 49.20 km in a straight line from the historical outlet. Without independent velocity or wave-speed bounds, this does not establish a minimum travel time.

Unknown Sutter and tributary storage, withdrawals, returns, Tisdale operation and Natomas Cross Canal discharge remain in the residual. A falling point stage does not quantify released storage.

These are reused attribution windows. Public topology and design documents do not supply current gate positions, pump histories or certified as-built ratings.

## Reproduction

python tools/validation/river_budget_attribution/fetch.py OBSERVATIONS

python tools/validation/river_budget_attribution/run.py APRIL_DATA PRIOR_BYPASS_OBSERVATIONS OBSERVATIONS NEW_OUTPUT

python -m pytest python/tests/test_river_budget_attribution.py -q

Plan SHA256 850f17ab15b970cc9639a6b8ad41fe16ddbdad0f17774480564f1d4d1d09f906; full result SHA256 1e9c66a1adfd2a7d6f8c22e9d27eb3c5f34a847be23dc24d90a2f3c1f1ac8855. Source receipts retain original public URLs, timestamps and hashes.

## Record history

- 2026-12-04 · Retrospective notebook write-up of the completed measured-boundary experiment; both improvements and the release-pulse regression retained.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-boundary-attribution-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-boundary-attribution-20261204.json)
