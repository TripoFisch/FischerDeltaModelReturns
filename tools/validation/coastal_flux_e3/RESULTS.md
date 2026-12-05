# E3: conserved added transport, unacceptable local gradients

**Do not promote E3.** The new transport representation preserves the added water budget throughout the frozen 14-day source window, including between hourly knots and after coefficient serialization. However, 35 of 1,345 tested times fail the unchanged gradient or tangential-jump requirements. Successful conservation arithmetic does not override those failures.

The original production correction remains unchanged. A separately declared, explicitly nonpromotable diagnostic finds a small radar regression, unchanged day-seven dye fractions and substantial time-step sensitivity shared with the existing control. These later results cannot retrospectively make this candidate physically eligible.

![E3 conservation and engineering gates](evidence/physical-checks.png)

## Question and method

E1 matched every shared Bay/coast edge discharge but its recovered nodal velocities added local continuity errors. E2 imposed exact cell budgets on nodal velocities, but produced excessive speeds and gradients. E3 tests a different representation: a continuous linear streamfunction whose rotated gradient is a constant transport increment inside each triangle. The actual carrier is the unchanged base velocity plus this transport divided by the local water depth. It is evaluated at the particle or observation point rather than projected back onto velocity nodes.

The fixed quadratic energy uses each triangle's mean bed depth as its reference. Boundary constraints match each of the 66 shared edges' integrated Bay transport and add no flow across land. The streamfunction makes the added field divergence-free inside every triangle and normal-continuous between triangles. Open-boundary increments balance the changed join transfer. This is a correction of an existing field, not a new two-way hydrodynamic solution.

Both source depth and velocity vary linearly between hourly knots, so their product and the constrained solution vary quadratically in time. Endpoint and midpoint solutions provide a temporal bubble. Four float32 high/low coefficient arrays preserve that solution without nodal velocity recovery. Corrected files require a new semantic format version so older readers cannot silently ignore the correction; ordinary legacy files remain unchanged.

All calculations use the actual serialized Bay and coastal geometry and depths. Both endpoints of float32 source fields widen to float64 before time interpolation, matching the native engine. The geometry adjustment and a development-stage interpolation precision correction were retained in the execution history before the full-cohort calculation. No physical coefficient or acceptance threshold was tuned to the full-cohort result.

## Fixed support and acceptance

The source window is 21 November 2026 00:00 UTC through 5 December 2026 00:00 UTC: 337 hourly knots and all three quarter-hour fractions in each of 336 intervals, giving 1,345 evaluated times. Every time is retained, including failures. The dates were already used in E1 and earlier dye experiments; this is development evidence, not an independent temporal holdout or an as-issued forecast.

The fixed flux tolerance is 0.01 m³/s. Maximum sampled speed and exact within-cell gradient may be at most twice the same-time control maxima. The largest interior tangential jump may not exceed the control's maximum speed. Every gate must pass in both double precision and the decoded high/low coefficient representation. Speed is sampled at seven prescribed points per triangle; it is not a certified global speed bound.

| Full-cohort measure | Decoded coefficient result | Fixed requirement |
|---|---:|---:|
| Times passing every gate | 1,310 / 1,345 | All 1,345 |
| Flux failures | 0 | 0 |
| Speed failures | 0 | 0 |
| Gradient failures | 26 | 0 |
| Tangential-jump failures | 9 | 0 |
| Maximum sampled speed / control maximum | 1.60421 | ≤ 2 |
| Maximum within-cell gradient / control maximum | 3.86645 | ≤ 2 |
| Maximum tangent jump / control maximum speed | 1.09588 | ≤ 1 |
| Maximum absolute seam-flow residual | 7.28e-11 m³/s | ≤ 0.01 m³/s |
| Maximum absolute per-cell added flux | 9.10e-12 m³/s | ≤ 0.01 m³/s |
| Maximum absolute added land-edge flux | 7.20e-13 m³/s | ≤ 0.01 m³/s |
| Maximum absolute internal normal-flow jump | 2.62e-11 m³/s | ≤ 0.01 m³/s |
| Maximum absolute global added boundary flow | 3.28e-11 m³/s | ≤ 0.01 m³/s |

Double precision has the same failure counts and effectively identical engineering ratios. The 26 gradient and nine jump failures are distinct times, so 35 times fail overall. No coefficient solve failed and no clock interval was omitted or extrapolated.

## What conservation does and does not establish

The added field changes neither the prescribed water level nor the baseline's absolute continuity residual. The maximum added per-cell continuity residual across this cohort is approximately 1.05e-17 m/s. Existing baseline storage/transport errors remain. In offshore cells the carrier represents the configured upper-water layer, not necessarily the full water column, so its absolute depth-transport ledger is not automatically a full-depth ocean water budget.

Matching integrated edge discharge does not match the donor's full spatial profile. A linear depth times a linear velocity has a quadratic normal-transport trace; E3 supplies only a constant increment along an edge. Remaining pointwise mismatch and tangential jumps are expected possibilities and are measured rather than hidden by the integrated balance.

An independent implementation re-derived gradients using two-by-two linear systems and integrated depth-times-velocity flux with Gaussian quadrature. It imported neither the candidate method nor its diagnostic functions. All **48,421 scalar comparisons** across 1,345 times and two precision modes agree; the maximum absolute discrepancy is 2.562e-9, with no gate disagreement. Its independently computed flux residuals are also negligible. **The independent audit passes while confirming the candidate's rejection.**

## Failure mechanism and next structural question

The retained diagnostic identifies a limiting geometry at triangle 1996: two prescribed join edges uniquely determine E3's constant transport vector. Dividing that vector by sloping depth creates a large velocity gradient. Changing the energy weight elsewhere cannot give that triangle an extra local degree of freedom. Other excessive tangential jumps occur between interior triangles, where continuous streamfunction does not guarantee continuous tangential transport.

A separate E4 declaration considers a quadratic streamfunction and a linear transport increment. It adds local freedom and can match two moments of the donor trace, but has no automatic smoothness guarantee. That bounded follow-up also fails four of its sixteen gradient checks and is not promoted; its [separate record](../coastal_flux_e4/RESULTS.md) retains the outcome. E4 is a new development experiment, not a relabeling of E3's failures.

## Post-outcome diagnostics

After the 35 failures were known, a dated amendment authorized bounded native, radar and dye diagnostics on the rejected field. Default serialization still refuses an ineligible candidate. Explicit rejected-diagnostic mode requires the complete ordered cohort, no coefficient or evaluation errors, all original flux and speed gates, and exact geometry/source/coefficient hashes. Every downstream result retains `promotion_forbidden=true` and `native_candidate_eligible=false`.

The actual native sampler passed 457,572 mean, surface and bed queries, with maximum velocity discrepancy 1.11e-16 m/s and no depth discrepancy against the decoded-field oracle. This proves the representation reaches the native point carrier; it does not validate integration over a long trajectory. The Rust workspace also passed 219 tests: 94 compute, 11 format and 114 math, with formatting and clippy checks.

### Matched radar: a small regression, with stronger simple controls

The primary comparison retains exactly 258,016 observed/model vector pairs over 328 hours and 1,507 observed cells. All 2,886 previously contained locations remain supported. Every branch uses the same physical observation coordinates and the actual serialized mesh; no candidate-specific censoring is allowed.

| Operator, same primary pairs | Raw remapped WCOFS | Existing control | Rejected E3 |
|---|---:|---:|---:|
| Model 2 m view, vector RMSE (m/s) | 0.246919 | 0.246376 | 0.247160 |
| Actual particle carrier, vector RMSE (m/s) | 0.240224 | 0.240758 | 0.241637 |
| Model top-level view, vector RMSE (m/s) | 0.248406 | 0.247710 | 0.248461 |

The zero-current reference scores **0.228959 m/s** on these same primary pairs, better than every model/operator above. The primary E3 change is a **0.3183% RMSE increase**. The two preselected late blocks also worsen by 0.1843% and 0.00756%, failing the fixed no-increase aggregate screens. Those block labels were inherited from the earlier contest; their dates are already exposed and are not new independent holdouts.

The largest supported late-block regional harm is Pacifica–Half Moon Bay in block B4: 0.165721 → 0.168304 m/s, a 1.56% increase. The fixed 5% regional limit passes there, while the stricter aggregate limit fails. B5's northern and outer-shelf regions improve slightly. The near-Golden-Gate region has insufficient support for either late-block screen, so the radar result cannot establish current quality at the actual inlet.

On the separate 182,723-pair exact-24-hour-repeat support, model 2 m RMSE is 0.232303 for the control and 0.233405 for E3; zero current is 0.216600 and the observed 24-hour repeat is 0.209277 m/s. These controls are hindcast references on their own common mask, not as-issued forecasts. All three time-operator sensitivities retain 187,678 common pairs; instantaneous, centered-hour and preceding-hour comparisons all worsen under E3. No clock convention was selected to improve its score.

An independent audit reproduces all 24,602 scalar comparisons across 2,016 branch panels, including regions, blocks, layers, zero/repeat controls, exact masks and observation-screen outcomes. Maximum discrepancy is 4.27e-14. The product measures approximately the upper metre; model 2 m/top views are approximations, while the actual depth-averaged or upper-water carrier is a different physical quantity. WCOFS assimilates radar, so this is not an independent contest against an unassimilated truth source. Raw here means the retained remapped WCOFS field, not an equal-grid native-source forecast comparison.

![Matched radar comparison and simple controls](../coastal_flux_e3_eval/evidence/current-comparison.png)

### Coupled time-step screen: failed in both branches

All 24 zero-explicit-diffusion cases close mass over 8,064 hourly ledgers, but **12 of 72 fraction gates fail**, with the same six failed site/metric combinations in both control and E3. For the 30-versus-15-second comparison, Chipps' mean absolute Delta occupancy difference is 10.25 percentage points; Richmond's current-outside-Gate difference is 8.04 points. The declared tolerance was 0.5 points with nonworsening refinement, and is not relaxed.

This is a **combined integration, exchange-cadence and stochastic-routing screen**, not an isolated deterministic ODE convergence test. Smaller calls to `Region.step_to` also shorten reach-exchange intervals. Mesh storage remains enabled even when explicit diffusion is zero. Network junction/pool routing is random, and the network's zero-dispersion channel step still consumes random draws. Crossing timestamps and already-advanced receiving reaches can add exchange-cadence delays.

Read-only examination of the six retained Chipps/Richmond control logs narrows the cause without claiming a fix. Richmond's first hourly detected Gate exit is 73 hours at all three steps, and none of these runs hands a particle to another reach before hour 332. Its 30–15-second median x separation is 0.086 m at 48 hours, 2.91 m at 72 hours and 2.01 km at 168 hours. At hour 155, all 4,096 reported particles change the inside/outside classification together between runs, with x medians 458.5 m apart and no handoff yet. Thus some large occupancy differences are a point-release classification effect, while appreciable position separation also develops inside the Bay before any E3 coastal or network influence. The logs contain x quantiles, not two-dimensional, parcel-matched displacement; they cannot identify the exact interpolation, shoreline, storage or path-sensitivity mechanism.

Chipps' first hourly detected handoff is absent at 60 seconds, at hour 142 with 30 seconds and at hour 192 with 15 seconds. It already shows x spread before those handoffs, consistent with enabled stochastic storage. A separate declared investigation separates internal step size from exchange cadence. No production integration change is justified solely by this failed screen.

### Full paired dye: unchanged day seven, mixed later differences

All 128 cases were freshly executed on the same new native engine: 64 matched releases for each branch, with the same four locations, four tidal phases, three diffusive seeds and a zero-explicit-diffusion control per phase. Every one of 41,856 hourly mass ledgers closes, with no lost join mass, unsupported transfer or outer-domain loss. All 64 newly executed control row sets match their prior legacy results exactly. The sites are frozen proxies from the earlier experiments, not reconstructions of unknown exact browser-click coordinates.

All 64 paired day-seven current-outside, coastal occupancy, cumulative exit/return, Delta occupancy and Suisun/Carquinez occupancy panels are unchanged. At the common calendar endpoint, the twelve diffusive phase/seed cases per site give:

| Release site | Control currently outside Gate | E3 currently outside Gate | Mean paired change | Paired range |
|---|---:|---:|---:|---:|
| Chipps proxy | 0.0305% | 0.0305% | 0 pp | 0 to 0 pp |
| Delta proxy | 0.00610% | 0.00610% | 0 pp | 0 to 0 pp |
| Richmond main-channel proxy | 47.4243% | 47.5830% | +0.1587 pp | −1.0010 to +1.4893 pp |
| Inside Golden Gate proxy | 65.4134% | 65.2852% | −0.1282 pp | −1.6846 to +1.5625 pp |

The Gate release has a mean 0.5351-percentage-point increase in coastal-mesh occupancy at the endpoint. That is a change in where supported tracer resides, **not permanent export**. Current-outside, ever-exited, ever-returned and gross mesh transfers are different quantities. All remain available in the full results. Chipps/Delta release contrasts remain unchanged; final upstream occupancy for the seaward releases can change slightly.

An independent local audit reads the two public raw replay archives directly. All 41,856 hourly mass ledgers and 88,272 scalar comparisons pass with zero discrepancy, including ten headline fate metrics, day-seven pair equalities and paired group means/ranges. This is an independent arithmetic check, not another particle-engine run. Legacy-control parity remains a separate retained comparison against its prior inputs.

![Paired dye curves on common release age](../coastal_flux_e3_eval/evidence/dye-curves.png)

The curves use the first 318 hours of common release age. The table instead uses the same final calendar time, so release ages range from 318 to 336 hours. Shaded phase/seed ranges are numerical variation, not confidence intervals or forecast probabilities. The shared time-step failures limit interpretation of small later changes. There is no observed spill in this comparison, no demonstrated improved flushing, and no forecast benefit. The physical and observation gates remain failed.

## Reproduction and evidence

- [Frozen E3 method and gates](plan.json) and [full-cohort extension](full_plan.json).
- [Method and serialization contract](README.md).
- [Independent audit, source, hashes and resource receipt](../coastal_flux_e3_audit/README.md).
- [Full-cohort numerical summary](evidence/full-summary.json), [retained numerical evidence](evidence/numerical-evidence.tar.gz), [coefficients](evidence/coefficients.npz), and [archive manifest](evidence/manifest.json).
- [Independent matched-radar receipt](../coastal_flux_e3_audit/evidence/radar-independent-audit.json) and [executed audit source](../coastal_flux_e3_audit/radar_audit.py).
- [Existing-log time-step diagnosis](../coastal_flux_e3_audit/evidence/convergence-diagnosis.json) and [reproducible checker](../coastal_flux_e3_audit/convergence_diagnosis.py).
- [Independent raw-dye audit](../coastal_flux_e3_audit/evidence/dye-independent-audit.json) and [executed checker](../coastal_flux_e3_audit/dye_audit.py).
- [All diagnostic artifacts and hashes](../coastal_flux_e3_eval/evidence/manifest.json), [public-only reproduction script](../coastal_flux_e3_eval/evidence/reproduce_public.py), and [successful local reproduction receipt](../coastal_flux_e3_eval/evidence/public-reproduction-local.json).
- [Raw control replays](../coastal_flux_e3_eval/evidence/paired-control.tar.gz), [raw E3 replays](../coastal_flux_e3_eval/evidence/paired-E3.tar.gz), and [full scores/receipts](../coastal_flux_e3_eval/evidence/receipts-and-scores.tar.gz).
- [Explicit post-outcome rejected-diagnostic amendment](../coastal_flux_e3_eval/rejected-diagnostic-amendment.json).
- [Separate E4 declaration](../coastal_flux_e4/plan.json).

The exact source series SHA256 is `300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c`. Full-cohort coefficient SHA256 is `c0478c438aa48b4fb3ccc330c2c25a3069221731810d8bd6897bf17b9485f141`; result SHA256 is `cc1ffc65e9184142ad94b83a4e6cb111261804bbd1519df7d0b6688ffc39fa02`. The independent receipt binds the actual producer source and both published geometry files.

The independent audit used 7.849317 CPU seconds and 337,940,480 bytes peak cgroup memory under a one-CPU, 2 GiB, five-minute bound. Three analytic audit tests passed before execution. The research run did not alter queue or weather services.

The public diagnostic evidence includes lossless scored radar vectors and support in files below the public asset-size limit, all raw paired and convergence replays, exact specifications, frozen evaluation source and receipts. With Python 3.12 or newer and NumPy, run `python reproduce_public.py EVIDENCE --work FRESH_DIRECTORY` against the downloaded evidence directory. The successful public-only reproduction checks 45,704 values, 821,050 scored radar rows across operator panels, and 49,920 mass ledgers. Those row counts combine repeated operator/replay panels; they are not independent observations. No native binary or full forcing archive is required for score reproduction. Rerunning the physical model still requires the separately hashed source forcing retained on compute.
