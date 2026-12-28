# Measured mainstem storage explains part of the Sacramento deficit

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-storage-operations-followup-20261204.html) · Rivers: connected storage and managed transfers · 2026-12-04 · completed

The unchanged median-width mainstem storage calculation accounts for 17.22% of the November transfer deficit, leaving 50.982 million cubic metres unexplained. It worsens the lower reach and April storm budgets. Public daily canal responses contain only missing values, so no managed return was invented.

## Question

Can independently measured stage changes, fixed storage geometry and public managed-transfer records explain the remaining Sacramento-to-Delta water gap?

## Method

Frozen plan 13530f2335e4fb7aa1d4a64b187c9f11c5f5dd374396aae61cb21ba4f6bf2367 at 2026-12-05T01:29:59.035818Z, before new canal values and November-transfer storage calculation. Prior event deficits were already known.

Reused zero/p10/median/p90 gauge-width cases, lengths and exact tangent formula from the prior storage experiment; no fitted width or delay. All five original BSL-expanded masks must remain supported.

Required the four prior same-mask storage totals to reproduce and checked cancellation across the internal Verona boundary. The November transfer mask is the new calculation.

Retrieved sensor 41 daily mean flow at SBC/RCO for March–April and October–November, preserving raw bytes and receipts; tested 7/30-day antecedents and all three fixed daily-label cases. Missing values block all totals.

Reviewed independent gauge-datum audit, old storage polygons, USGS canal series metadata, and the district public SB88 telemetry archive; proposals and nominal pump capacity never substitute for actual flow.

## Measured

Original covered hours, stage-supported hours, same-mask storage volume and unresolved upper/lower/exterior budgets for every width case.

Prior calculation parity, adjacent-reach cancellation, raw daily-source coverage, metadata/geometry gate status, compute resource and execution receipts.

## Results

November transfer: 246 covered hours retained. Upper deficit 61.588356 million m³ (−69.544214 m³/s) becomes 50.982071 million m³ (−57.567831 m³/s) after median mainstem release 10.606285 million m³; 17.22% of the original deficit accounted.

The unchanged p10/p90 upper storage cases leave 51.815142/49.113434 million m³ unresolved; these are sensitivity cases, not total-storage bounds.

November transfer lower-reach residual worsens +6.820792→+11.328248 m³/s. Whole-reach residual improves −62.723422→−46.239583 m³/s.

Upper median-case residuals: April pre-origin −22.674→−12.379; April release +21.956→+0.866; April storm −36.554→−44.404; full November −60.791→−53.930 m³/s. Lower-reach magnitude worsens in every median-case window.

All five original masks retained; four old storage totals reproduce within 3.73e−9 m³ and exterior cancellation within 7.46e−9 m³. Eight focused tests passed.

All four canal data requests succeeded but all 254 rows were −9999. Every daily and antecedent managed-source total remains unknown, not zero. USGS alternative series end 2025-09-30; the acquired district archive contains 2020/2021/2023/2024, no 2026 records.

Compute result SHA 4d64cc87c8713f45a373e9f48b2d07b6b8668a865fd4d52d13674847f4d6f8f3. Runtime 0.315138 CPU seconds, 49,053,696 peak bytes; normal worker and GEFS restored/active.

## Physics

Temporal stage differences and independently measured old gauge-section widths identify a plausible mainstem storage term on exact original masks. This omits Sutter and lateral storage; unverified stage datums and connected geometry block a bypass volume. Canal intake is not an observed return below BSL, and upstream river releases already pass FSB.

## Prediction

No forecast improvement has been established. These reused events measure water-budget attribution. The upper November deficit shrinks under the old tangent-width assumption, while lower-reach residual magnitude increases and both April storm reaches worsen.

## Decision

Keep explicit storage and source accounting, including all harms. Do not fit the remaining deficit into runoff, gauge bias or a storage coefficient. Obtain verified connected Sutter/Natomas geometry and gauge datum ties plus actual return/gate operations before adding a new flux; no production parameter changed.

## Limitations

Old gauge-section widths are not surveyed reach-wide geometry; their p10/p90 are not statistical or proven physical bounds. The geographic line postdates April. Sutter, floodplain, bank and tributary storage are omitted.

SB1–SB3 lack a verified absolute stage datum tie. A station elevation or nearby leveed-polder polygon does not establish connected wet-storage hypsometry. Survey-service retrieval failures are preserved.

Canal intake destinations, losses, return fractions and transit are unknown; some return may already pass BSL. Older stored water and missing managed transfers remain unconstrained.

These events were already examined, with revised observations and no as-issued forecast test. A reduced budget residual is not proof of better travel-time or forecast skill.

Execution warning: systemd ignored RuntimeMaxSec for Type=oneshot; the requested 600-second wall-time cap was ineffective. CPU/memory caps were active and the job completed within the same timestamp second. Future jobs must use TimeoutStartSec.

## Reproduction

tools/validation/sacramento_storage_operations/run.py PRIOR_ATTRIBUTION_RESULTS_JSON STAGE_OBSERVATIONS CANAL_OBSERVATIONS OUTPUT; source bytes and exact code hashes are in the declaration and source archive.

python -m pytest python/tests/test_sacramento_storage_operations.py -q

Compute directory: /srv/fdmr-compute/research/budget-salinity-20261204d/storage-operations; unit fdmr-storage-operations-d1; frozen source archive SHA 2a261dbd65e2c8f75a7569f493db1ec96471d74277261d5d16069482909a0a7a.

## Record history

- 2026-12-04 · Opened before new storage/operation calculations. Prior rainfall and river deficits were already known; detailed cases are not yet frozen.
- 2026-12-04 · Finite plan frozen before new canal values and transfer storage outcome. Canal availability and bypass datum/geometry gates failed explicitly. Compute completed all fixed cases, preserving lower-reach and April-storm harms; no parameter retuned. RuntimeMaxSec/oneshot warning retained.
- 2026-12-04 · Independent read-only review verified all 60 reach/width/window scalar terms, shared masks, signs and conservation arithmetic. No material correction; all lower-reach and storm regressions retained.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-storage-operations-followup-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-storage-operations-followup-20261204.json)
