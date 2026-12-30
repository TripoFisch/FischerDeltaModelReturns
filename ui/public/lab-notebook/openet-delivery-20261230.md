# Can the Delta recover a complete week sooner when providers publish late?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/openet-delivery-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Earlier queries can recover more history under stable delays but leave the area average behind when service resumes. The diagnostics now distinguish a request date from the last usable day.

## Question

When all six Delta boxes are late, can one scheduled request per box use the most recent supported day instead of repeating the same three endpoints?

## Method

Trace the public product description and request schema first. Do not use a key, send a provider data request or change real caches. Use the last documented date counts only to initialize synthetic boxes. No issued hydrology or holdouts enter the replay.

Compare the current 0, 7, 14 day cutoff rotation with a longer fixed ladder and a bounded per-site interval search using only previous responses. Replay a complete 31-day month in two-day slots starting 30 December. Simulate delays from zero through 35 completed days inclusive, a later recovery, staggered boxes, sparse holes, overlap-only service, empty replies, unavailable network, HTTP 404 and quota failures. No extra calls. No query for a day in progress. Score seven days over all boxes. Repeat with shifted start and a second variable lag sequence before a decision.

Check operational reporting separately for retained days and ambiguity when a scheduled poll fails. Retain a candidate only for demonstrated gains under delay without worse common support in the current short-lag or service-restored controls. No fitted threshold or attribution of the observed 404 response to a specific cause.

## Measured

Mean and worst loss of common end date relative to available complete readings, time to first advance, total calls, refusals and unchanged previous data. Report missing weeks separately and end dates as inclusive days.

## Results

Each schedule costs 96 calls in 31 days. Starting on December 30, the 15 constant short delays averaged 4.64 days behind available common support under the original schedule. An adaptive search reduced this to 2.21 days. For the 21 longer delays it reduced the mean from 6.11 to 1.63 days.

When an 18-day delay disappeared on day twelve, average lost time rose from 0.97 days under the original to 1.87 on the extended ladder and 4.97 for the adaptive search. The shifted start also worsened. Neither passed. The four-day shift can leave the original with three missing days per sustained long-delay case, counted apart from average lag.

The checks page displayed an exclusive midnight as the final included date. In Chromium a fixture now shows a December 29 request, December 17 in one stored series, December 16 as the last shared day, and 13 days behind the last complete day. Missing and legacy inputs passed too.

The 76 Python tests include twelve outage cases. Poll failures keep an eligible prior date visible without advancing it.

## Physics

A complete week requires seven days for all six boxes. These tests change neither the estimated depth nor the hydrology.

## Prediction

No live forecast error or actual provider recovery is established.

## Decision

Keep the date reporting correction and the original schedule. Two recovery strategies follow separately. No new ET values were introduced.

## Limitations

Provider errors are ambiguous. These simulations are about data availability and reporting, not forecast skill. No live probes or protected data.

## Reproduction

Run python tools/validation/openet_delivery_20261230/compare.py and compare with results.json. Offsets refer to December 30. All area data are constructed, with prior end dates from the earlier availability investigation.

Run python tools/validation/openet_delivery_20261230/dates.py with Playwright and Chromium and python -m pytest -q python/tests/test_openet*.py.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Replayed 276 combinations of service behavior, schedule and start. Confirmed older values remain visible after request failure while missing days remain unknown.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/openet-delivery-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/openet-delivery-20261230.json)
