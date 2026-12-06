# Proposed next transport candidate — frozen comparison scope

Status: design only, 6 December 2026. No candidate implementation or execution is authorized by this document. Preserve the published donor-cell diagnosis; this is the next experiment, not a demonstrated improvement.

The first candidate should be a conservative limited-linear reconstruction in the existing native scalar kernel, enabled explicitly for supported channel cells. Keep the existing donor-cell path as the default and as the declared fallback. Do not change momentum, CFL, coupling tolerances, physical dispersion, entrainment or mixing to improve the plume.

## Why this candidate

The 24 manufactured controls isolate substantial donor-cell spreading with zero physical mixing. They do not explain the separate 125 m / 30 s hydraulic anomaly. The first candidate therefore changes only scalar reconstruction on the already accepted water transfers.

Piecewise-linear reconstruction with nonlinear limiting is a standard route to a higher-order conservative scheme; limiting necessarily reduces accuracy near discontinuities and extrema. “Second order” is a smooth-solution property, not a promise for the sharp front or every moving-layer case. See [van Leer’s original method](https://www.sciencedirect.com/science/article/pii/0021999179901451) and [Sweby’s limiter analysis](https://epubs.siam.org/doi/abs/10.1137/0721062).

Two feasible options are:

| Option | Benefit | Main obligation | Decision |
| --- | --- | --- | --- |
| Limited-linear swept-volume reconstruction on a simple channel | Positive donor partitions; direct use of the accepted water; small change to the shared kernel | Explicit wet support, channel orientation and outgoing-volume partition | Implement first, with one fixed minmod limiter |
| Higher-order candidate flux plus conservative flux correction | A natural route to several faces and active dispersion | Bound concentration against final water volume; jointly limit all incident correction fluxes | Defer; do not quietly add it after inspecting first-candidate scores |

Flux correction must limit a cell’s combined incident corrections, not spend its budget independently at each face; this is the general approach described by [Zalesak](https://www.sciencedirect.com/science/article/pii/0021999179900512). Neither option permits negative-inventory clipping.

## One implementation used by controls and real advances

Add an explicit transport-scheme selector with donor-cell as the unchanged default. Both real `advance` APIs and the prescribed-carrier exporter must call the same production scalar implementation. The new reconstruction cannot live only under `cfg(test)` or in a Python replica. Keep the ignored exporter as a driver, not a second solver.

Retain the current water limiter and its accepted signed face volumes `F_f = q_f * h`. Compute water once. Never use a reconstructed velocity, a separately integrated carrier, or scalar-dependent water flux. Preserve the old operation order when the donor-cell selector is used; require bitwise baseline reproduction after refactoring.

Use one generic reconstruction/partition routine for salt and dye. Each scalar’s nonlinear slope may depend on that scalar and water only. In particular, dye must never select salt’s limiter, water transfer, timestep, density, velocity or instability coefficient. Do not force salt and dye to share a limiter selected by the more restrictive tracer. Document this distinction from the current identical linear transport weights.

## First supported geometry and reconstruction

Support wet cell-layers on unambiguous one-dimensional paths or periodic rings. Validate actual incidence and consistent left/right orientation, with two distinct neighboring cells; do not infer a stencil from arbitrary `prev`/`next` indices at a junction. Cell lengths and layer water volumes may differ. Use the existing wet-layer threshold, not a new calibrated depth cutoff.

For cell-layer `i`, let initial water be `V_i > 0`, scalar inventory `M_i`, and concentration `C_i = M_i / V_i`. Reconstruct concentration in a local water-volume coordinate `v` on `[-V_i/2, V_i/2]`:

`C_i(v) = C_i + b_i v`.

Use `b_i = minmod((C_i-C_L)/((V_L+V_i)/2), (C_R-C_i)/((V_i+V_R)/2))`; minmod is zero for opposing signs and otherwise the smaller signed magnitude. This fixes the limiter before outcomes; no compressiveness parameter sweep. Verify both reconstructed endpoints lie within the neighboring concentration range and remain nonnegative. A failed finite/support check selects the recorded donor-cell fallback before any transfer is accepted.

Let accepted outgoing water on the left and right be `a_L,a_R >= 0`, with `a_L+a_R <= V_i`. They remove disjoint end strips of the donor. Integrate the linear profile exactly:

```
left scalar amount  = a_L * [C_i - b_i*(V_i-a_L)/2]
right scalar amount = a_R * [C_i + b_i*(V_i-a_R)/2]
retained amount     = (V_i-a_L-a_R) * [C_i + b_i*(a_L-a_R)/2]
```

These three amounts sum to `M_i` analytically. Compute positive retained/incoming contributions rather than update an inventory and floor its negative result. A zero slope must take the exact existing arithmetic path, including constant concentration. Validate the finite-precision partition and closure independently; any guard at donor exhaustion must be tied to machine roundoff, recorded, and act on the proposed partition before acceptance. No mass tolerance may turn a negative accepted inventory into zero.

For a uniform one-way carrier, the exported mean becomes `C_i + (1-nu)*DeltaC_i/2`, with `nu=a_R/V_i`; this provides the time-centered swept-volume correction. For varying water and flow, prove consistency with the accepted-volume update and measure the actual order. Do not label the full first-order hydraulic/split algorithm second order.

For constant `C`, the identity is `M_i_new = C * V_i_new`, including divergent flow and changing layer thickness. This is stronger than conserving total tracer. Mass/tracer consistency is an explicit coupling property in [Bradley et al., Islet](https://gmd.copernicus.org/articles/15/6285/2022/gmd-15-6285-2022.html).

## Fallback and interaction rules

- **Junctions and uncertain stencils:** zero slope for the entire donor cell-layer, across every outgoing face. This preserves the existing joint water donor limit for fan-out. A face receives the donor’s one accepted scalar amount; the other owner takes its exact opposite. Do not call this a second-order junction scheme.
- **Ports:** prescribe incoming concentration exactly as the current boundary contract does. No invented external gradient. Initially use zero slope for port-adjacent cell-layers; expose this first-order boundary buffer and its frequency. Reversal simply selects the actual donor on each accepted substep.
- **Nearly dry layers and wetting fronts:** use the existing donor-cell treatment. Never reconstruct across a vanished layer or move its inventory to another layer to make a stencil.
- **Horizontal dispersion:** first candidate falls back to the current full horizontal scalar update whenever dispersion is active. Reconstructed advection can leave a different retained scalar concentration, so the old water-only dispersion reserve alone does not prove the reconstructed scalar budget. Do not silently spend it twice. A later conservative flux-correction or explicitly analyzed splitting design needs its own frozen test.
- **Vertical entrainment/exchange:** retain the existing post-horizontal accepted-water and symmetric-exchange operations, using their post-horizontal inventories. Do not reuse pre-reconstruction concentration. Keep their coefficients and direction laws unchanged, with separate accounting witnesses and proportional-scalar checks.
- **Density feedback:** improved salt advection may legitimately change the next hydraulic step. Native runs with identical salt and hydraulic inputs but different dye must remain bitwise identical in water/salt/velocity. In coupled runs, distinguish direct passivity from small differences in Picard stopping caused by dye residuals.
- **Ledgers:** form each face’s final accepted scalar flux before recording gross in/out. Recording a low-order amount and its signed correction as separate crossings would invent gross exchange. Preserve the present per-layer, per-substep sign semantics.

The deferred flux-correction alternative would start from the full positive low-order update, use final water `V_new` for scalar bounds `V_new*C_min <= M_new <= V_new*C_max`, and share each limited antisymmetric face correction between its owners. Sum all positive/negative correction demands per cell before choosing the minimum adjacent allowance. Salt and dye limit independently; zero concentration must remain zero. It would require a separate proof for ports, dry support and active dispersion before replacing the fallback.

## Comparisons fixed before implementation outcomes

Baseline identifiers: merged main `a73aa097d48638a247a95ce3c27a9c4bb7ff8df9`; current control source archive `d4c8e5fb62b8a1d9254c8252fd2cf3a53518b44a9774c5c2d54cc58ae54e4768`; 24-case plan SHA `3b074e25b7e111ff907de10cdf25dce0ab5be590be6d20dd4e159e93854b6157`. Retain the published scorer and evidence unchanged. Bind the next run manifest to their exact final hashes before executing the candidate.

1. Run all current **24 controls**, both smooth and hat profiles, both layers, all nine common times, all three grids and both advective Courants. Same carrier, release, closures and endpoints; no additional fit, lag or mask. Compare donor-cell and candidate using the unchanged continuum references, periodic tails, chart/circular moments and every reported harm.
2. Freeze a candidate scorer version before outcomes. Keep the exact donor-cell Fourier answer as the baseline check and a named comparison, not a hard equality requirement for the different nonlinear scheme. Retain all conservation, carrier, clock, positivity and support gates. Independently integrate a small piecewise-linear donor profile to check accepted strip amounts without importing the producer.
3. Rerun the prior **31-case final Gate matrix plus all six refinement cases** with both selectors. The donor-cell selector must reproduce the existing scientific arrays exactly. The candidate must retain every completion, refusal, safeguard, owner inventory, gross transfer and runtime; changed density-case trajectories are differences, not measured improvements.
4. Include the **five retained finer-step/Courant controls**, with their regular endpoints and shortened final interval. Keep the original 125 m / 30 s anomaly visible. A scalar change is not evidence of a hydraulic repair.
5. Add a small fixed invariant suite: a wet divergent/convergent channel with constant concentration; two outgoing faces approaching donor exhaustion; four-port fan-out and full drain; signed port reversal; active dispersion fallback; vertical entrainment/exchange; dry support; proportional salt/dye; zero and large dye variants; save/restore and fork parity. Include nonuniform cell lengths/volumes and reversed face orientation. Exercise the actual production selector, not a test-only flux implementation.

No limiter variants, physical coefficient adjustment or post hoc case selection in this round. If the first candidate fails, retain it and write a new hypothesis before another variant. A future high-order junction or active-dispersion extension is a separate experiment.

## Decision and evidence

Hard gates are nonnegative accepted inventories, constant-concentration consistency, reciprocal water/salt/dye ledgers, preserved scalar independence, bounded reconstruction, truthful fallback counts and baseline-selector parity. Use the current declared floating-point accounting tolerance; do not loosen it to pass a candidate.

Report every snapshot and each profile/layer common-time RMS continuum error. Progress to a reviewable opt-in candidate only if every manufactured case’s common-time RMS error is improved or unchanged within declared arithmetic tolerance, with no new positivity/bounds failure; preserve individual-time harms even when the common-time score improves. If a case is worse, report it and keep the default unchanged. Three grids and two Courants establish only the observed refinement behavior; discontinuous-front errors and the overall coupled hydraulic order need separate interpretation.

Retain actual requested/accepted water, scalar face amounts, initial/final inventories, limiter/fallback flags and all failure receipts. Use compressed numeric chunks below 8 MB per public file; no evidence overwrite. Before any compute run, freeze source, scheme selector, matrices, scorer, accounting tolerances, resource/time/storage caps and this comparison plan. Root coordinates the bounded compute allocation; this document launches no job.

Even a successful candidate would support reduced artificial scalar spreading under these controls. It would not establish physical mixing, optimal layer count, stable regional hydraulics, spill fate or measured Golden Gate skill.
