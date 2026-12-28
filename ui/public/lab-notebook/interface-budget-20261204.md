# Bay/coast exchange: mixed current gains and an unclosed constituent contract

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/interface-budget-20261204.html) · Bay and coastal interfaces · 2026-12-04 · completed

The default Delta-to-Bay flow is net seaward over the live November 21–December 5 record, and three reported release areas have continuously wet mesh paths offshore. Surface-current corrections show small mixed changes, not a general skill gain. Large salinity adjustments remain field corrections without coupled salt or heat accounting. The separate particle replay is needed to explain individual plume behavior. A later screenshot-triggered check confirms a southern coast receiver-domain gap and kilometre-scale handoff relocation; this is now a concrete nearshore geometry priority.

## Question

Does matched water flow also give consistent constituent exchange, and do corrections improve the same observed surface currents? Do the user-reported Chipps and Richmond traces reveal a global reversed-flow or disconnected-mesh problem?

## Method

The original two 48-hour windows, November 26–28 and December 2–4 UTC, were frozen before field outcomes. They are reused historical diagnostics, not independent forecasts. Each has 49 hourly knots. Snapshot archives preserve exact raw and published bytes.

After the user identified a November 21 Chipps release in the live cycle, a separate flux plan was frozen before scoring that period. Published default and own-solver variants retain their actual support; a shorter own-solver period is never compared directly with the full default period.

Wet-triangle water and scalar-product inventories are integrated exactly for the linear representation. Boundary proxies use production outward-normal midpoint discharge, split positive and negative flow before summation. Source and corrected scalar branches use identical published water/current.

Raw and published 2 m surface currents share radar time, cell and finite-value masks; native-top and depth-mean panels remain separate. Existing published geographic masks define North Bay. Wet connectivity and fixed-point velocity checks respond to the user report; they do not follow particles.

## Measured

Default live flux: 337 hourly knots, 25 crossings, 336 complete intervals. Own solver: 185 knots starting November 27 08 UTC. Seven analytic regression tests and an independent saved-trace flux arithmetic check.

Bay radar: 9,576 and 9,016 pairs. Coast radar: 23,312 and 33,601 pairs, with all four fixed regional panels retained. Repeated cells and hours are not independent samples.

All 337 sampled hours have a fully wet triangle path offshore from Chipps, approximate Richmond and Gate-inside test triangles. These paths require every vertex depth above 0.1 m.

Seven successful bounded jobs used 10.175 CPU seconds total; largest memory peak 259.6 MiB. Three counterfactual-builder failures are retained with their fixes or restricted support.

## Results

Default gross Delta-to-Bay volume is 4,438.68 million m³ and opposite-direction volume 4,166.10 million m³; net is +272.579 million m³, or +225.35 m³/s. Individual channels can still have inland net flow and tidal reversals.

On the exact shorter own-solver support, default mean flow is −24.0696 m³/s and own solver −24.8409 m³/s. The Bay field is shared, while instantaneous Delta cut discharges differ by up to 35.56 m³/s. The full-record-versus-short-record apparent contrast is chiefly different dates.

Bay surface vector RMSE changes from 0.3005 to 0.3012 m/s in November and 0.2085 to 0.2078 in December. Coast changes from 0.2597 to 0.2574 and 0.2161 to 0.2141. Some fixed coastal regions worsen; there is no established material or statistical gain.

North Bay station-plus-seam salinity changes at fixed water average −8.004 and −8.630 PSU; Suisun/Carquinez alone −9.627 and −10.461. These may correct biased source salinity, but they change inventory without paired donor debits or density feedback. They are not seam-only effects or kilograms of salt.

The coast reconstruction passes November velocity parity at 0.0000115 m/s but fails December at 0.01262 m/s. December intermediate reconstruction is therefore a donor/cache diagnostic, not the proven original issue. Missing matched profile stages remain unavailable.

At Chipps the first-three-day local mean eastward current changes from raw +0.03567 to published −0.11494 m/s: the correction makes this point more westward. This cannot establish a parcel trajectory or disprove trapping elsewhere. The Bay/coast edge lies beyond the physical Golden Gate, so those two crossing outcomes must be counted separately.

Late screenshot diagnostic: three southern Bay handoff-edge midpoints lie outside every coast triangle, 2,080.43 m, 575.46 m and 1,304.94 m from the recipient boundary. The coast has a diagonal shore-classified offshore edge from (−122.55638,37.63462) to (−122.52359,37.66029). Exact native locate_near/take_parcel accepts all midpoints and ±150 m normal probes only after relocation within its existing 5 km radius. This is a real represented-domain discontinuity, not merely unmatched mesh nodes; it is not an observed physical shoreline or exact screenshot georegistration.

At December 4 13 UTC, shared-node carried-current jumps have RMS 0.1143 m/s and maximum 0.2292 m/s while integrated discharge mismatch is only 1.07 m³/s. Total-flow matching does not establish pointwise velocity continuity. Coast upper-100-m and Bay carried-depth representations are retained; these are model differences, not observed error.

A frozen full mesh rebuild localizes the three missing Pacifica seam edges: all 65 survive overlap and wet/short screening (2,241 triangles); largest_piece then deletes two disconnected triangles, leaving 2,239 triangles and 62 shared edges. These are exactly Bay edges [3705,7776], [7457,7463], [7457,7776]. The existing coast configuration already records the coarse WCOFS land-mask mismatch.

At fixed model-high-water phase markers, 150 deep-Richmond case-cycle intervals have mean outside-mass change +0.94 percentage points: 66 positive, 59 negative and 25 zero. Cycles are modeled phase controls, not observed current reversals or independent environmental samples; no steady flushing rate is established.

## Physics

Water matching is a numerical interface constraint, not complete conservative salt/heat coupling. The scalar offsets demonstrate a substantial missing inventory/flux contract. Fixed-point mean currents and wet connectivity rule out only narrow explanations; they do not validate flushing, density circulation, spill dispersion or offshore return.

## Prediction

These are reused historical fields, numerical controls and paired radar diagnostics. WCOFS assimilates HF radar, so coast agreement is not independent validation. Neither 14-day forecast skill nor a calibrated probability of return is established.

## Decision

Retain the discharge-matching correction while investigating actual plume paths, handoff losses, phase and location. Use separate physical-Golden-Gate and far-offshore crossing counts, and inland regional mass fractions rather than a furthest dot. Prioritize a conservative constituent interface and independent North Bay current/profile validation before promoting a new transport forecast. Prioritize the southern nearshore mesh coverage/shore classification and remove reliance on kilometre-scale receiver relocation through an independently validated geometry change; do not enlarge the snap radius or disguise the edge visually. Before promoting the interface, repair nearshore ownership using valid Bay/source coverage and require a final connected shared-edge/no-gap gate; then repeat flux and tracer-return tests. No production geometry was changed in this audit.

## Limitations

PSU·m³ and °C·m³ are proxies, not salt mass or heat. Boundary concentration times discharge is a diagnostic, not the solved constituent donor flux. Whole-mesh water residuals include remapping, shore flux and omitted terms, not a verified FVCOM budget error.

The represented Bay mesh includes an offshore buffer; only about 7.65–7.68 billion m³ lies inside its existing Golden Gate mask. The coastal layer is capped at 100 m and is not the whole ocean.

Raw u/v counterfactual support ends December 4 21 UTC, 333 hours after release. No missing final hours were filled. It intentionally breaks corrected seam flux and is unsuitable for deployment.

User screenshots are simulation traces, not field observations. The initial Richmond eddy comparison was withdrawn; approximate release-location controls are not the exact user click.

Deployed source-file hash parity does not identify the already-loaded browser WASM binary. No production field, service or viewer was changed by this audit.

The later edge check was prompted by a simulation screenshot after the primary results. Exact native acceptance/relocation was tested, but no new shore-reflection trajectory or external current validation was performed.

Zero lost parcel mass can coexist with kilometer-scale nearest-mesh relocation across this geometry gap. The causal build-stage audit does not justify filling WCOFS land with invented currents or retaining disconnected recipient triangles.

Dissolved dye uses depth-mean Bay currents and an upper-100-m coast average (both full-depth means at the sampled 55–80 m join); the primary radar comparison uses a distinct 2-m surface view. Small surface-score gains do not validate the tracer carrier.

## Reproduction

Canonical archives and research outputs are retained at /srv/fdmr-compute/research/whole-system-hour-20261204f/bay. The public execution receipt lists exact archive hashes, source-file parity, bounded resources and failed attempts.

Use run.py for the signed crossing/inventory audit; coast.py and bay_radar.py for paired currents; constituents.py and regions.py for inventory/flux decomposition; connectivity.py for wet paths and local means. The source archive and input manifests preserve frozen bytes.

Run python -m pytest python/tests/test_interface_budget.py -q. The retained independent-flux-audit.json recomputes positive, negative and net totals from saved traces with a separate segment loop.

## Record history

- 2026-12-04 · Opened before new field outcomes. Two fixed historical windows selected for a storm diagnostic and recent completed period; no independent forecast claim or production mutation.
- 2026-12-04 · Completed during the authorized research hour (December 5 UTC, December 4 local). Original windows and user-triggered probe provenance are distinct. All mixed outcomes, reconstruction failure and unsupported final raw hours retained; no production change.
- 2026-12-04 · Late user offshore-edge screenshot prompted an additional geometry/current check. Actual missing receiver coverage and native relocation verified; physical current accuracy and exact image alignment remain unproven. No production geometry changed.
- 2026-12-04 · Reproduced exact deletion of two disconnected coastal triangles and three shared edges at largest_piece on frozen inputs; added repair requirements without changing production geometry.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/interface-budget-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/interface-budget-20261204.json)
