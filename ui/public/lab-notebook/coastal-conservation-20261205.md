# Conservative coastal transport: budget preserved, local gradients still fail

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-conservation-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

E3 preserves the added water budget at all 1,345 checks but is rejected: 26 gradient failures and nine tangential-jump failures remain. Its separately authorized diagnostic worsens matched radar accuracy slightly, leaves all matched day-seven dye fractions unchanged, and fails a time-step sensitivity screen shared with the control. Production remains unchanged.

## Question

Can a conservative transport field match each Bay/coast edge without creating water-budget errors or unacceptable local current gradients, and what do the remaining failures mean for transported dye?

## Method

Use the same already exposed 21 November–5 December 2026 source window, exact serialized Bay/coast geometry and unchanged control water levels. This is development evidence, not an independent event or an as-issued forecast.

Represent the correction by a continuous linear streamfunction. Its rotated gradient is a constant transport increment within each triangle; divide by the actual point depth and add it to the unchanged base velocity. Do not project the result back onto velocity nodes.

Match integrated Bay transport at all 66 shared edges, add zero land flux, and preserve every cell's added water budget. Use a fixed energy reference depth. Endpoint and midpoint solutions preserve quadratic time dependence between hourly fields.

Test all 337 hourly knots and three quarter-hour points in each of 336 intervals, in double precision and actual high/low float32 coefficient reconstruction. Retain every failure. Require flux residuals at most 0.01 cubic metres per second, speed and gradient ratios at most 2, and tangential-jump ratio at most 1.

After the physical failures were known, declare a separate rejected-diagnostic mode for native, radar and dye checks. It requires complete exact inputs and every original flux and speed gate, but remains explicitly forbidden from production promotion. No threshold is relaxed.

## Measured

Per-cell, shared-edge, land-edge, internal-normal and global added flux; exact within-cell velocity-gradient extrema; seven-point sampled speed and interior tangential jumps.

Absolute continuity including the prescribed water-level slope is reported separately. Zero added divergence preserves the baseline residual; it does not establish globally correct hydraulics.

Independent arithmetic using two-by-two gradient solves and Gaussian edge integration, without importing the candidate's method or diagnostics. Native point parity and subsequent current/dye diagnostics are separate checks.

## Results

1,310 of 1,345 times pass every gate. Both precision modes retain the same 35 failures: 26 gradient failures and nine tangential-jump failures. There are no flux or sampled-speed failures and no coefficient failures.

Maximum serialized speed/control ratio is 1.60421; gradient/control ratio reaches 3.86645 against the fixed limit of 2; tangential-jump/control-speed ratio reaches 1.09588 against the fixed limit of 1.

Maximum serialized seam-flow residual is 7.28e-11 cubic metres per second. Per-cell added flux is at most 9.10e-12, land-edge added flux 7.20e-13, internal normal-flow jump 2.62e-11, and global added boundary flow 3.28e-11 cubic metres per second. These are numerical conservation checks, not measured environmental errors.

An independent audit passes all 48,421 scalar comparisons across both precision modes, with maximum discrepancy 2.562e-9 and no gate disagreements. Its success confirms the retained physical failures. The audit used 7.849317 CPU seconds and 337,940,480 bytes peak memory.

The failure diagnostic identifies a triangle with two prescribed join edges that uniquely fix the constant transport correction. Sloping depth then creates a large velocity gradient. Other interior edges retain excessive tangent jumps. A separate higher-order representation is being investigated; E3's result is not reclassified.

Actual native point sampling passes 457,572 mean, surface and bed queries with maximum velocity discrepancy 1.11e-16 metres per second and no depth discrepancy. The Rust workspace passes 219 tests, formatting and clippy. This verifies implementation, not trajectory or field accuracy.

On the exact 258,016 primary radar pairs over 328 hours and 1,507 observed cells, model 2 m vector RMSE worsens from 0.246376 to 0.247160 metres per second (0.3183%). Raw remapped WCOFS scores 0.246919 and zero current 0.228959. The actual carrier and top-level panels also worsen; these different depth operators are reported separately.

Both preselected late-block aggregate screens fail: RMSE increases 0.1843% and 0.00756%. The largest supported regional harm is Pacifica–Half Moon Bay in B4, +1.56%; B5 northern and outer-shelf scores improve slightly. Near-Golden-Gate support is insufficient in both late blocks. The exposed dates are not new holdouts.

On the separate 182,723-pair 24-hour-repeat support, the 2 m control scores 0.232303, E3 0.233405, zero current 0.216600 and observed repeat 0.209277 metres per second. All three time-operator sensitivities worsen under E3. An independent audit reproduces 24,602 scalar comparisons across 2,016 panels with no discrepancy exceeding 4.27e-14, retaining every original observation mask.

All 24 coupled-step cases close mass across 8,064 hourly ledgers, but 12 of 72 fraction gates fail in the same site/metric combinations in both branches. Chipps Delta occupancy differs by 10.25 percentage points on average between 30- and 15-second steps; Richmond current-outside-Gate occupancy differs by 8.04 points. The fixed 0.5-point tolerance is retained.

Existing logs show Richmond path separation before any reach handoff: median x difference between 30- and 15-second runs grows from 0.086 m at 48 hours to 2.01 km at 168 hours. First Gate exit is detected at hour 73 in all three step sizes. An all-or-none inside classification difference occurs at hour 155 with 458.5 m x separation. The logs do not retain full two-dimensional, parcel-paired positions.

All 128 fresh paired dye runs conserve mass over 41,856 hourly ledgers, with no lost join mass, unsupported transfer or outer-model loss. All 64 fresh control row sets exactly reproduce their prior legacy results. Every matched day-seven outside-Gate, coastal occupancy, cumulative exit/return, Delta and Suisun/Carquinez panel is unchanged.

At the common final calendar time, diffusive Richmond outside-Gate occupancy changes by +0.1587 percentage points on average across phases/seeds, with paired changes from -1.0010 to +1.4893 points. The Gate release changes by -0.1282 points, ranging from -1.6846 to +1.5625. Chipps and Delta release contrasts remain unchanged. These mixed changes do not demonstrate improved flushing.

The Gate release has a mean +0.5351-point change in coastal-mesh occupancy at the endpoint. Supported coastal residence is not permanent export. The three-seed/four-phase ranges describe numerical variability, not environmental confidence intervals.

An independent checker reads the public raw dye archives and reproduces 88,272 scalar comparisons over all 128 cases and 41,856 ledgers with zero discrepancy. A separate public-only reproducer verifies all retained diagnostic scores and raw ledgers without a native binary or full forcing archive.

A separately declared higher-order E4 follow-up also fails four of sixteen development gradient checks. Independent vertex-gradient calculations confirm those failures; its own record retains the rejection rather than treating it as a remedy already achieved.

## Physics

The added transport is conservative across cells, shore and time interpolation. Its local velocity field nevertheless fails the declared gradient and tangential-jump requirements. The base field's existing absolute continuity errors remain, and the upper-water offshore carrier is not automatically a full-depth ocean budget.

## Prediction

Matched radar accuracy worsens slightly; zero current and 24-hour observed repeat remain stronger controls on their respective common masks. Day-seven paired dye fractions are unchanged and later changes are small and mixed. The shared coupled-step screen fails. No forecast improvement, observed spill accuracy or calibrated flushing probability is established.

## Decision

Do not promote E3. Retain the production correction and the tested experimental conservation infrastructure. Preserve every failed gate and prioritize the existing trajectory integration, storage and coupling sensitivity before interpreting small coastal dye changes as physical improvement. The separate higher-order follow-up also remains rejected.

## Limitations

Integrated edge matching does not reproduce the full quadratic donor normal-transport profile. Normal continuity does not guarantee tangential continuity or an acceptable particle path.

Speed uses seven prescribed sample points per triangle; the recorded within-cell gradient bound is analytic. Neither an arithmetic audit nor a short native test replaces temporal convergence and field validation.

All source dates and release locations are reused development support. There is no independent temporal or spatial holdout and no claim of 14-day forecast skill.

Baseline level and transport residuals are preserved. Offshore capped-layer transport must not be described as a complete ocean water budget.

The radar and dye diagnostics were authorized after the physical failures were known. Their purpose and nonpromotable status remain visible rather than being presented as the original acceptance test.

Radar measures approximately the upper metre. Model 2 m and top-level views are approximations; the actual particle carrier averages a different layer. WCOFS radar assimilation prevents calling this an independent observation holdout.

The time-step screen changes both per-reach integration and Region exchange cadence. Zero explicit diffusion leaves stochastic mesh storage and network routing active, and crossing/receiver timestamps introduce cadence effects. This is combined stepping, coupling and routing sensitivity, not an isolated deterministic integrator-order estimate.

The preserved point-release logs provide only x quantiles. Large inside/outside fraction changes can represent a coherent point crossing a classification boundary; they are not directly a two-dimensional position-error measurement.

Dye releases use the frozen proxy sites from the earlier study. Exact original browser-click coordinates are unavailable. Current outside, ever exited, ever returned, gross handoffs and model-exterior loss have different meanings.

Dye plots use the common first 318 hours after release. Endpoint tables use the same final calendar time, corresponding to release ages of 318–336 hours.

## Reproduction

The frozen source-series SHA256 is 300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c. Full-cohort coefficients hash to c0478c438aa48b4fb3ccc330c2c25a3069221731810d8bd6897bf17b9485f141; results hash to cc1ffc65e9184142ad94b83a4e6cb111261804bbd1519df7d0b6688ffc39fa02.

Run the independent audit with the archived coastal-currents input root, full-i1-results, and native-i6 source root. The linked audit README gives the exact command, source/input hashes, three analytic tests and resource receipt.

Default candidate serialization refuses the failed cohort. Any rejected-diagnostic run must explicitly opt into the dated amendment and preserve native_candidate_eligible=false and promotion_forbidden=true in its output.

The independent radar audit imports no producer scoring functions and recomputes every retained branch/layer/block/region, zero/repeat baseline, time-operator panel and acceptance screen. The six-log timestep diagnosis binds its inputs to the original execution and specification hashes.

For public score reproduction, collect the linked evidence files into one directory, then run python reproduce_public.py EVIDENCE --work FRESH_DIRECTORY with Python 3.12 or newer and NumPy. No native model or full forcing archive is needed to reproduce the published scores. Re-executing the physical field construction still requires the separately hashed forcing retained on compute.

The public-only reproduction passes 45,704 checks across 821,050 scored radar rows and 49,920 mass ledgers. These counts combine repeated time-operator and replay panels; they are not counts of independent field observations.

## Record history

- 2026-12-05 · Recorded the completed full-cohort conservation test and independent audit before the rejected-field radar and dye diagnostics finished. Retained all 35 engineering failures and the explicit no-promotion decision. This page will record the separately declared diagnostic outcomes without changing that eligibility verdict.
- 2026-12-05 · Added independently audited matched-radar regressions and the failed 24-case combined stepping/coupling screen. Confirmed stochastic storage remains active with zero explicit diffusion, and retained x-only limits on the first-handoff diagnosis. No gate or production behavior changed.
- 2026-12-05 · Completed all rejected-field diagnostics and independent raw-dye arithmetic. Added complete public scored-vector, replay, specification and source evidence, plus successful public-only reproduction. Marked the experiment completed while keeping its physical verdict Rejected and production unchanged.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-conservation-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-conservation-20261205.json)
