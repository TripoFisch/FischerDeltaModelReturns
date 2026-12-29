# Was a future Keswick release published before launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-inventory-20261229.html) · Scheduled releases · 2026-12-29 · completed

The source archive supplies forecasts of water entering Shasta and reaching Bend. A release instruction available before each start remains unverified.

## Question

A hindsight substitution of measured release changes cut downstream error in two storms. Can we replace that substitution with information genuinely known at launch?

## Method

Audit the earlier California-Nevada River Forecast Center archive definitions, station codes, product types and publication clocks. Check Bureau of Reclamation, CDEC and public meteorological bulletins for archived plans or reservoir forecasts. Preserve issue and modification times, document whether a series represents Shasta inflow, outflow, storage, Keswick, managed release or downstream discharge, and distinguish an actual plan from an agency forecast.

## Measured

No use of a later observed release or retrospective operating report as an issued forecast. Do not substitute Shasta outflow or Bend flow for Keswick. Report missing schedules as unavailable. List sources, usable lead, files and matching support.

## Results

All 28 launches had both products within the 20-hour publication limit. Modification times were 2.74–6.09 hours after the nominal 12 UTC cycle. The deterministic files supported nine complete days and the ensembles of 42–45 members supplied fourteen.

SHDC1 is full natural flow. KWKC1L is a local inflow. KES sensor 7 records effective changes but lacks the first publication and revision history needed for a forecast.

## Physics

Reservoir input, outlet and downstream river discharge have separate clocks and mass balances.

## Prediction

No direct operational Keswick release competitor was established on these dates.

## Decision

Keep the scheduled series diagnostic and use the supplied inflow only with explicit attribution.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-inventory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-inventory-20261229.json)
