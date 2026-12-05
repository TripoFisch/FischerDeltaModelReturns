# Bay/coast interface audit and live Chipps support checks

The published interface is not globally reversed: the default Delta-to-Bay
net flow is seaward over the captured November 21–December 5 record. The tested
release locations also have a continuously wet mesh path offshore. Neither
fact proves a particular plume flushes correctly. The paired current checks
show small, mixed differences; the constituent correction changes substantial
inventory without a coupled salt/heat ledger. These are diagnostic results,
not an independent forecast-skill claim or a reason to remove correction.

## What was frozen and what was added

The original plan was frozen at 2026-12-05 03:09:03 UTC, before its field scores:
November 26–28 and December 2–4, each 49 hourly knots/48 hours, using source caches and
immutable publications already on the runner. They are reused historical
windows, not held-out events. Plan SHA256:
`396b71fffcb5257913bc55f87eb9fb10b9732a35898a7d985bdcc28c8b48a541`.

The user then identified the live November 21 Chipps release, and later a
Richmond main-channel release. A separate [probe plan](probe-plan.json) froze
the November 21 00 UTC–December 5 00 UTC flux check before those values were
evaluated. Location/connectivity diagnostics are responses to that report,
not independent test selection. Existing published geographic labels supplied
the North Bay inventory decomposition. Their additional declaration precedes
regional values, but follows the whole-mesh result. User screenshots and
descriptions are qualitative simulation traces, not environmental observations.
The user withdrew the initial Richmond eddy comparison; it is not field evidence.

Captured live regional issue: `20261205T0115Z`, created 02:24 UTC, default version
`dsm2`; Bay `20261204T2100Z`, coast `20261204T0300Z`, Delta
`20261205T0015Z`. The index's `e8b618921458` code token is a content-version
identifier, not a verified Git commit. Critical deployed runner files
(`region.rs`, `mesh/mod.rs`, Bay/coast drivers and current correction) have
identical SHA256 to the research checkout. This does not identify the exact
WASM binary already loaded in a browser.

## Signed flow and the reported upstream plume

Across all 25 Delta/Bay crossings, the default version has 337 common hourly
knots and 336 complete intervals. Positive below means Delta toward Bay:

| Quantity, November 21–December 5 | Result |
|---|---:|
| Gross Delta-to-Bay volume, split per crossing before summation |4,438.68Mm³|
| Gross Bay-to-Delta volume |4,166.10Mm³|
| Net Delta-to-Bay volume |272.579Mm³|
| Mean net Delta-to-Bay flow |225.35m³/s|
| Default Bay-side mismatch at the main eastern cuts |up to about 1.8m³/s|

Gross quantities retain tidal reversals and circulation between different
cuts; net flow is their difference. Individual cuts can have inland net flow:
channel 511 averages−62.74m³/s and 51 averages−16.78m³/s, while 434 averages
+193.21m³/s and 300 +50.47m³/s. These examples are a description of the published
fields, not measured truth. Full per-cut signs, ranges and support are in
[results](evidence/results.json). Small default boundary mismatches include
published coordinate/depth rounding and FDF quantization; they do not recreate
the prepublication zero-tolerance geometry.

The own-solver variant starts November 27 08 UTC, so a November 21 own-solver
replay is not supported. Its 185 hourly knots give−24.8409m³/s. The default
on **the same knots** gives−24.0696m³/s. Comparing either shorter-window
value to 225.35 would manufacture a version difference from different dates.
Bay fields are identical between these versions, while their Delta cut flows
differ instantaneously by up to 35.56m³/s. Therefore the shared Bay field is
not exactly corrected to both versions' discharge.

An independent nested-loop positive/negative integration and direct signed
trapezoid reproduces the saved flux totals within 0.000013m³ on billion-m³
volumes. This checks arithmetic, not hydrodynamic truth.

All 337 hours have a triangle-adjacency path whose every vertex has water depth
above 0.1 m from each fixed test triangle to a Bay/coast edge: Chipps 379,
Richmond 5102, Golden-Gate-inside 8101. This sufficient wet-path test excludes a
disconnected/dry barrier along every route at the sampled hours. It does not
prove advective connectivity, residence time, or the absence of shoreline
reflection elsewhere. The Bay/coast join is outside the physical Golden Gate,
spanning longitude−122.95009 to−122.4938 and latitude 37.65272 to 38.03066.
**No coast entry is not equivalent to no Golden Gate exit.** The published
`mouth.inside` mask is needed for the latter.

At the fixed Chipps triangle centroid, the first 3 days' mean eastward component
changes from raw +0.03567 m/s to published−0.11494 m/s; the first 7 days change
from−0.00055 to−0.11086 m/s. The correction makes the local mean more westward.
These Eulerian averages do not follow particles through spatially varying
currents and cannot clear a trapping or handoff defect. The parent experiment
owns the actual trajectory, release-phase, diffusion and location controls.

The supplied raw-u/v-only counterfactual uses exactly the published node order
and preserves published level, geometry, network, coast and diffusivity. Its
raw support ends December 4 21 UTC: 334 knots, 333 hours. It must be compared at
3/7 days or 333 hours, never silently extended to 336 hours. This deliberately
breaks matched interface flux, so it is an attribution experiment, not a
deployable alternative. Float32 output preserves decoded controls exactly.

## Current agreement on identical radar support

Vector RMSE compares the model vector with the observed vector; smaller is
better. Surface branches use the same2 m operator, time/cell mask,2 km distance
gate and 50% radar availability rule. Cells/hours are correlated, so thousands
of pairs are not thousands of independent tests. The radar footprint cannot
establish North Bay current accuracy. WCOFS assimilates HF radar, so coast
agreement is not an independent source-model holdout or an as-issued forecast.

| Mesh; fixed window | Pairs | Raw surface RMSE m/s | Published surface RMSE m/s |
|---|---:|---:|---:|
|Bay; November 26–28|9,576|0.3005|0.3012|
|Bay; December 2–4|9,016|0.2085|0.2078|
|Coast; November 26–28|23,312|0.2597|0.2574|
|Coast; December 2–4|33,601|0.2161|0.2141|

Coast surface regional RMSE changes are also retained:

| Fixed region | November raw→published m/s | December raw→published m/s |
|---|---:|---:|
|Point Reyes–Bodega|0.2319→0.2334|0.1665→0.1626|
|Join water|0.2839→0.2838|0.2554→0.2528|
|Half Moon Bay–Pescadero|0.2831→0.2787|0.2196→0.2104|
|Shelf break|0.2684→0.2691|0.2353→0.2355|

Aggregate improvements are about 0.001–0.002 m/s and are not uniformly regional.
There is no material or statistically established improvement claim here.
Depth-mean/upper 100 m and native-top panels are retained separately in the
evidence; better agreement at a different depth is not a like-for-like
correction win. Complex correlation magnitude and veering are both reported;
a magnitude near1 alone does not imply the direction is right.

The coast current reconstruction agrees with the archived November field to
0.0000115 m/s, passing the declared 0.0001 m/s diagnostic parity tolerance.
December misses it, maximum 0.01262 m/s. Therefore December's reconstructed
intermediate seam is a current-cache/donor diagnostic, not a proven exact
reconstruction of that older publication. The raw-versus-archived observation
scores remain explicitly those two frozen fields. No missing historical
profile observations or correction stages were invented: before/after profile
skill remains unsupported by this archive.

## Water and constituent accounting

Water/scalar inventories integrate linear depth and the product of linear
depth and concentration over wet-clipped triangles. Boundary flow uses the
production midpoint outward-normal convention. Scalar flux is local midpoint
concentration times that discharge, then piecewise-linear time integration.
It is **a diagnostic proxy**, not the model's solved constituent advection.
Salinity-volume has unitsPSU·m³, temperature-volume °C·m³. Neither is kg salt
or heat; no density or heat-capacity assumptions convert them here.

At identical published water and currents, station-plus-seam modification
changes represented Bay salinity inventory by a mean−155.119billionPSU·m³
in November and−169.745billionPSU·m³ in December. Temperature changes are
−9.038 and−11.653billion°C·m³. The whole represented mesh includes a large
coastal buffer: roughly 38billionm³, of which 7.65–7.68billionm³ lies inside
the existing physical-Golden-Gate mask. It must not be called the Bay's
observed volume.

| Existing geographic mask | November mean salinity offset PSU | December offset PSU |
|---|---:|---:|
|Inside Golden Gate|−3.763|−4.079|
|Central Bay|−2.508|−2.907|
|South Bay|−0.946|−0.941|
|San Pablo Bay|−6.978|−7.497|
|Suisun Bay and Carquinez Strait|−9.627|−10.461|
|North Bay, existing San Pablo+Suisun masks|−8.004|−8.630|

These offsets may improve agreement with gauges when the source salinity is
biased. They are not evidence that correction worsens water quality. They do
show why matching water discharge cannot be described as conservative ambient
salt/heat coupling: the adjustment is not paired with a donor inventory debit
and does not feed density changes back into hydrodynamics. The archived Bay
source scalar permits the **combined station-plus-seam** increment; it does
not identify the seam alone. The coast reconstruction isolates its seam, with
the December parity qualification above. Its mean scalar offsets across the
represented upper 100 m domain are−0.0292/−0.0320 PSU; this small domain mean
does not bound a much larger local seam offset.

Published water storage change plus all-boundary outward volume leaves
90.90Mm³ in November and270.22Mm³ in December; raw/remapped counterparts are
91.60/271.82Mm³. These residuals include the representation's shore leakage,
quadrature/remapping, and omitted storage/source terms. They are **not a
verified FVCOM water-budget error**. The paired scalar proxy ledgers and
correction inventory changes are retained in full, without forcing closure.

## Decision and reproducibility

### Late screenshot check: a real southern receiver-domain gap

The user's later screenshot showed a sharp offshore plume edge west of Daly
City/Pacifica. This prompted a separate diagnostic, after the original scores,
of the existing southern join and December 4 at 12/13/14 UTC. It did not select
a new current parameter or claim an exact georeferenced screenshot match.

Three Bay handoff edges have midpoints outside **every** coast triangle,
not merely different node segmentation. Their closest recipient-boundary
distances are 2,080.43 m, 575.46 m and 1,304.94 m. The coast mesh ends with a
diagonal **shore-classified** edge from longitude/latitude
(-122.55638, 37.63462) to (-122.52359, 37.66029). This is a represented-water
boundary in an offshore area, qualitatively consistent with the straight
plume edge; exact screenshot alignment and the true coastal current still
require external spatial/current evidence.

An exact native `MeshTracer.locate_near`/`take_parcel` probe confirms all three
midpoints and points 150 m on either side are accepted **after relocation**
within the existing 5 km recovery radius. Thus conservation can conceal a
spatial discontinuity: a handoff can move a parcel hundreds of metres or
kilometres into the recipient domain. No native time-stepped shore-bounce
experiment was performed, so acceptance is not claimed to prove reflection.

At December 4 13 UTC the 63 exactly shared join nodes have a carried-current
vector jump of RMS 0.1143 m/s, maximum 0.2292 m/s; southern nearby points differ
by roughly 0.009–0.054 m/s. Integrated interface discharge differs by only
1.07 m³/s. Matching total discharge therefore does not make the local vector
field continuous. These are each engine's carried velocities, including the
coast's upper-100-m convention where relevant, not independent observations or
a proof that one source model has the correct velocity.

This finding raises a concrete next priority: make the southern nearshore
receiver coverage and shoreline classification physically defensible, then
repeat matched trajectories and boundary-vector checks. Do not hide the
problem by increasing the snap radius or merely smoothing the rendered plume.
The [paired-current diagnostic](evidence/southern-seam.json),
[point-in-triangle and segment-distance audit](evidence/southern-seam-geometry.json)
and [actual native receiver probe](evidence/native-receive-probe.json) preserve
the exact coordinates, input hashes, algorithms and all nine test outcomes.

### Original audit decision

Keep the water-discharge matching correction while diagnosing particle paths
and the explicitly observed handoff-loss gate in the separate tracer work.
Do not select a faster-flushing field merely because it looks reassuring.
Priorities are a signed constituent exchange/inventory contract, matched
profile/current evidence in North Bay, and an actual Golden-Gate entry/exit
and re-entry test with trustworthy observation/release support. Use physical
Gate crossing and offshore-domain crossing as separate outcomes, and inland
regional mass fractions rather than the single furthest rendered dot.

Seven analytical tests pass: wet clipping, exact linear-product inventory,
constant-scalar increment, counterflow/sign reversal, missing-time exclusion,
rotated-vector interpretation and nonfinite rejection. A sibling reviewed
signs, scalar integration and paired masks; a later strict hourly-spacing
assertion hardens the connectivity means without changing the contiguous
retained sample. Seven successful jobs consumed10.175 CPU seconds total,
largest memory peak259.6 MiB, each limited to 1 CPU and 2 or 8 GiB with swap disabled
and an enforced `TimeoutStartSec`. Original failed builder attempts are
retained: manifest ownership, lossy-I16 roundtrip, and missing raw final hours.

Canonical full inputs and outputs:
`/srv/fdmr-compute/research/whole-system-hour-20261204f/bay`.
[Execution and archive hashes](evidence/execution-receipt.json),
[signed flux traces](evidence/flux-traces.npz),
[independent arithmetic check](evidence/independent-flux-audit.json),
[Bay radar](evidence/bay-radar.json), [coast comparisons](evidence/coast-results.json),
[scalar fluxes](evidence/constituent-fluxes.json),
[geographic inventories](evidence/regional-inventories.json),
[connectivity and point currents](evidence/connectivity.json), and
[counterfactual field receipt](evidence/counterfactual-receipt.json) retain all
reported panels, including harms and failed gates. Reproduce with the scripts
in this directory, the frozen archive paths and a native `fdmr_py` runtime;
the README and execution receipt give the exact roles and constraints.


## Exact source of the three missing coastal seam edges

The dissolved-dye carrier also needs its own validation: Bay uses a
depth-mean current and coast uses the configured upper-100-m average (the
full depth on shallower shelf water). The primary radar score uses a 2-m
surface view, a different vertical observation operator. Its small improvement
does not validate the depth-averaged tracer carrier or this offshore plume.
At the sampled 55–80 m-deep join, both carriers are full-depth means, so the
upper-100-m convention does not itself explain the measured jump there.
Floating and sinking substances can use other vertical views.

A read-only rebuild on the frozen WCOFS grid and published Bay geometry reproduces the gap. All 65 required Bay-to-coast edges survive Delaunay insertion, overlap screening and wet/short screening. The last screening leaves 2,241 triangles. `fdmr_plugins.roms.mesh.build` then applies `largest_piece` at line 161: it drops two disconnected triangles, removing exactly Bay edges [3705,7776], [7457,7463] and [7457,7776]. Final output has 2,239 triangles, 1,213 nodes and only 62 shared join edges. The following node remap silently removes the absent join nodes/edges rather than rejecting the incomplete seam.

This is consistent with the existing `regions/sf-bay-delta/coast.toml` note that those three Pacifica edges lie where WCOFS's coarser coast is land. The build-stage reproduction identifies the exact deletion step; it does not establish a trustworthy ocean velocity in that land mask. The separate native probe demonstrates that `locate_near` accepts the affected points after 575–2,108 m relocations. Therefore zero lost tracer mass does not establish a continuous, correctly placed mesh interface.

No production mesh changes were made. Repair must give the nearshore strip a physically supported owner—potentially retaining the higher-resolution Bay coverage and rebuilding the local seam—while respecting source coastlines and field support. Merely keeping two disconnected triangles, widening the 5 km snap, or inventing WCOFS velocity on land is insufficient. A regression must run the full final builder, require every declared handoff edge to be a recipient boundary with one connected wet receiving cell, check donor/receiver side probes without kilometer-scale snapping, and reject gaps or overlapping ownership before publication. Repeat the matched flow budgets and tracer return tests after any actual geometry repair.

The stage script and JSON receipt are in `evidence/seam-generator-stage-audit.*`, with frozen grid, Bay geometry and generator-source hashes. This diagnostic did not alter those inputs or the production generator.

## Complete modeled tidal-cycle comparison

The separate `audit_tidal_cycles.py` audit uses high-water peaks from the existing
deep-Richmond model level, with fixed 8-hour minimum spacing and 0.05 m prominence,
accepting next-peak periods of 10–15 hours. These are model-level phase markers,
not observed tidal turns or exact current reversals. Across 150 published
case-cycle intervals, outside tracer mass changes by a mean +0.94 percentage
points, with 66 increases, 59 decreases and 25 ties; changes range from -12.50
to +16.48 points. Phase/seed cases and repeated intervals are not independent
environmental samples. This supports substantial return flow, not a steady
flushing rate or permanent removal. The complete receipt is
`evidence/tracer-tidal-cycle-summary.json`.
