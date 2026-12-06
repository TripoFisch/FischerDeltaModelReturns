# Bay ↔ layered Golden Gate strait ↔ regional coast

Status: bounded synthetic coupling prototype under verification, 6 December 2026; real-geometry replacement remains a proposal. The research layered solver has new scalar transport and corrected salt numerics, but no production Gate/coast model or boundary is replaced. This follows the [Gate operator assessment and evidence](../../tools/validation/gate_operator_ladder/README.md), its [mixed results and unsupported views](../../tools/validation/gate_operator_ladder/RESULTS.md), and the existing [N-layer salt-wedge prototype](salt-wedge.md).

The intended replacement is a short, wide, deep, reversing Gate channel between the remaining Bay domain and a new nearshore/offshore module. Ports define the exchange; adding a port does not itself provide hydraulic feedback. The scientific question is whether this reduction improves independently observed exchange and profile structure while preserving the coupled budgets.

## Domain ownership

```mermaid
flowchart LR
    B[Remaining Bay domain] <--> G[Short layered Gate strait]
    G <--> C[New regional nearshore/offshore module]
    F[External far-field ocean boundaries] --> C
```

| Owner | Exclusive modeled water and interfaces |
| --- | --- |
| Bay | Water landward of a surveyed Bay–Gate cut; retains its other boundaries. Remove the Gate replacement's cells, storage, flux correction and particle ownership from the parent. |
| Gate | Water between the Bay-side and ocean-side cuts, including its bathymetry and any declared lateral subdivisions. Owns its evolving free surface, layer volumes, momentum and transported inventories. |
| Regional coast | Water seaward of the Gate cut within a separately declared nearshore/shelf domain. Replaces the existing carrier wherever their domains coincide; receives no duplicate Bay/Gate storage or particles. |

Both sides of each internal cut use the same geometric face partition, or an explicit conservative intersection map. Every wet volume, flux face and parcel has one computational owner: no overlap, missing strip or simultaneous old/new carrier. Source datasets may overlap as forcing evidence without creating duplicate modeled water. Record cut coordinates, bathymetry, vertical extent, shore faces and all parent-cell removals in the experiment manifest.

The new coast module can take tides, sea level, density profiles and compatible incoming characteristics from an external regional/global source at its far-field boundary. It need not model the whole Pacific. Boundary placement, reflection, truncation and sensitivity must be tested. A top-100-m carrier cannot silently stand for a full-depth strait budget; any lower boundary or omitted exchange needs an explicit model and ledger.

## Diagnostic nesting versus two-way replacement

A **prescribed-boundary diagnostic** drives Gate ports from retained Bay/ocean time series. It can test the strait solver and observation operator, but changes in Gate flow do not alter its parents. Report it as nested and one-way, even if flow reverses or particles travel both ways.

A **two-way replacement** advances receiving and sending modules over a common exchange interval, allowing each to respond to the other's water-level/pressure and flux solution. Use a compatible characteristic/interface formulation or an iterated, rollback-capable solve; do not independently impose incompatible stage and discharge at the same subcritical boundary. Matching at each cut does not require the sea levels at the two ends of the Gate to be equal: their difference drives flow.

The published Bay carrier is coarsened external SFBOFS output with corrections, not a prognostic Bay hydraulic solver. A source-field adapter cannot create two-way momentum response merely by accepting new port values. The genuine option therefore requires a demonstrated responsive Bay-side solver/adapter or an explicitly limited feedback formulation. Existing one-way roles are documented in [the block contract](../contract.md#9-how-it-maps-to-what-runs-today) and [current capabilities](../current-model.md).

## Port contract and budgets

| Quantity | Required contract at both cuts |
| --- | --- |
| Position and datum | Horizontal CRS, geographic realization, surveyed face geometry, bed and free-surface vertical datum, conversion provenance and validity interval. Preserve unsupported conversions; do not equate remote tide gauges or unrelated datums. |
| Clock | UTC instants, averaging intervals, source epoch, exchange/substep bounds and missing-data policy. Integrate exchanges over the same interval rather than matching endpoint samples alone. |
| Normal and components | One physical normal and tangent with opposite outward normals for neighboring owners; explicit EN/projected/along-channel transforms. Check signed normal discharge and reciprocal transfers under ebb and flood. |
| Layers and water | Moving layer interfaces, wet areas, volumes and signed discharges. Remap **flux amounts** through actual wet cross-sectional overlap, not just concentrations or velocity. Sum layer transfers to the section transfer; retain simultaneous opposing layer flows and separate integrated in/out volumes. |
| Salt and tracers | Exchange upwind inventories/loads with each water transfer; preserve conservative scalar mass and declared reaction/source terms. Practical-salinity × volume is a salt-content proxy, not automatically kilograms of salt. Record conversion, units and density assumptions. At net-zero discharge, keep opposing loads separately rather than dividing by zero to infer a concentration. |
| Momentum and heat | Declare advective momentum, pressure traction and applied stress conventions at the cut, including the reduction to/from a channel section. Use equal/opposite interface contributions and record physical body/boundary sources separately. For heat, define temperature scale, density, heat capacity and reference energy; include surface/bottom heat fluxes or explicitly restrict the experiment to isothermal physics. |
| Residual carry | Keep signed water, salt/tracer and heat discrepancies by port and step, iteration count and convergence status. Bound any carried residual against exchanged inventory, include it in total closure and expose the terminal carry. A finite-iteration mismatch is not exact same-step conservation; never erase it by concentration resets or silent final corrections. |

Restart files must retain all layer states, interface history needed by the integrator, pending carries and source versions. Parcel transfers are additional bookkeeping, not evidence that ambient water, salt, heat or momentum closes.

## Bounded prototype, 6 December 2026

The [frozen synthetic plan](../../tools/validation/gate_coupling_prototype/plan.json) connects a rectangular layered strait to two finite storage columns through the research [coupler](../../tools/validation/gate_coupling_prototype/coupling.py). The columns respond through their volumes, levels, moving interfaces and scalar concentrations. They have no momentum equations or heat ledger and are test doubles for the Bay and coast. This verifies a limited feedback interface; it does not implement either regional parent solver or the domain replacement above.

The native solver now transports one passive dissolved scalar alongside salt. It shares accepted water transport, dispersion and vertical exchange coefficients, but never contributes to density. Salt and tracer use pre-transport donor concentrations and a combined outgoing budget across faces; dispersion cannot spend inventory already exported by advection. This corrects a salt-creation defect previously hidden by a nonnegative inventory floor. Python's existing `Layered.advance` arguments and return shape remain available through the corrected solver. `advance_transport` additionally returns salt/tracer and water amounts by port and layer, keeping inflow and outflow separate. Preserving the old call shape does not preserve the defective numerics.

For each accepted step, one integrated native port/layer transfer is applied with opposite signs to the strait and its adjacent column. External additions and withdrawals have their own water, salt and tracer ledger. Boundary-state iteration changes the guesses, not the accepted transfer amounts. Failure or exhausted iteration restores every owner and the accepted clock; there is no residual carry or hidden retry. The plan retains in-memory checkpoint comparisons, not a disk restart or cross-version restart capability.

The ports use declared matching layer identities, even when the owners' interfaces evolve differently. They do not conservatively intersect unrelated vertical meshes. Finite columns require wet layers. Temperature stays fixed; settling, buoyant/surface transport, windage, bed inventories and lateral momentum are outside this experiment. Salt content is reported as practical salinity times volume; the dye's declared concentration and mass units are separate.

The [reviewed synthetic results](../../tools/validation/gate_coupling_prototype/RESULTS.md) retain the original matrix b with 30 of 31 cases complete and its rejected density case. A bounded scalar endpoint-guess safeguard completes all 31 cases in matrix d and all six refinement cases in matrix e. All 36 previously completed b/c cases retain identical scientific arrays, accepted metadata and checkpoints; the failed case retains its accepted prefix, with one scalar-guess retraction recorded at the step beginning 4,380 s. Accepted inventories and transfers are not clipped. Spatial transport remains strongly grid-sensitive, and the fine-grid timestep/Courant response is nonmonotone; the original anomaly remains in the evidence. Accounting and completion checks establish neither spatial convergence nor observed Gate skill. The comparison remains synthetic, with finite storage test doubles and no real Bay/coast replacement.

The [source intake](../../tools/validation/gate_coastal_intake/README.md) identifies 20 retained historical files with temperature, salinity and currents, but no supported two-port replacement geometry yet. The existing parcel crossing line is not a pair of coupling cuts; vertical-datum ties and initialization remain unsupported. Modern geometry or forcing cannot silently supply a historical accuracy claim.

## Reuse and candidate resolution

The next [frozen transport controls](../../tools/validation/gate_transport_controls/RESULTS.md)
isolate the actual scalar kernel with prescribed carriers and zero physical
mixing. All 24 cases match the independent discrete donor-cell solution and
conserve dye, yet show substantial artificial spreading. Finer cells improve
shape errors; smaller fixed-grid transport steps increase this scheme's
diffusion. The private extraction leaves three coupled replays byte-identical.
The separate [opt-in reconstruction comparison](../../tools/validation/gate_transport_candidate/RESULTS.md)
improves all 96 prescribed-carrier groups, with donor cell still the default.
Its 94 coupled controls close their budgets while retaining the hydraulic
anomaly; changed coupled retention is not a demonstrated accuracy improvement. The
[hydraulic diagnosis](../../tools/validation/gate_hydraulic_diagnostic/RESULTS.md)
now predicts and reproduces a growing grid mode from repeating unequal native
steps. Equal partition suppresses the exposed oscillation but fails a broader
changing-clock stability test. It remains a feature-gated diagnostic, with
unchanged production defaults. The separate
[barotropic midpoint study](../../tools/validation/gate_barotropic_midpoint/RESULTS.md)
now preserves a common energy balance on fixed positive geometry, including an
explicit prescribed-boundary work ledger. Its 30 manufactured graph cases pass
the frozen checks and time refinement gives second-order convergence, while
coarse retained clocks still produce large phase/state errors. Accurate timing,
nonlinear depth, moving layers, density and wet/dry transitions require further
work. Scalar mixing must not be tuned to hide an unstable current field.

The subsequent [time-accuracy controls](../../tools/validation/gate_midpoint_accuracy/RESULTS.md)
address timing within that same fixed-coefficient manufactured model. All 30
source IDs remain represented by 21 exact graph inputs plus a separate
oscillator. Step doubling accepts two actual midpoint half steps, with rejected
trials contributing no transfers or work. All 22 adaptive controls meet the
predeclared 2.5% maximum common-time energy-weighted state-error target; the
worst error is 1.60466% against the exact semidiscrete solution. Integration
cost is 378.44 CPU seconds across the cohort, 3.22 times the finer fixed-step
control. All 66 ordinary runs finish; a separate intentional cap control
refuses with unchanged state and zero committed exchanges. The target is a
global norm, not a pointwise bound or a continuum/field-skill claim. Fixed
positive geometry remains essential; nonlinear geometry, density feedback,
wet/dry transitions and real parent coupling still require their own numerical
contracts and tests. Neither this standalone controller nor its midpoint
operator is selected by the native layered solver.

Reuse [`fdmr_math::layered`](../../crates/fdmr-math/src/layered.rs): it evolves N-layer area, face momentum, salinity and a passive dissolved tracer with density pressure, interfacial stress, entrainment, bed/bank friction, wind and reversing level ports. Its temperature is currently one block parameter, and its along-channel momentum is scalar. The [`Layered` Python binding](../../crates/fdmr-py/src/lib.rs) exposes this research solver. The older [`layered.Coupled`](../../python/fdmr_plugins/layered.py) targets a Saint-Venant network and carries residual water to the next step; it is distinct from the finite-column prototype above. Complete regional mesh-side momentum/heat and scalar exchange contracts still need design and tests.

Freeze **1, 2, 4 and 8 vertical layers** as a resolution comparison, with declared interface initialization, mixing laws, identical geometry/boundary evidence and comparable time/space accuracy. Four is a candidate, not an assumed optimum. More layers do not supply a missing mixing law or guarantee better predictions.

Separate vertical from lateral resolution: compare a single section-wide stack with a small number of parallel lanes having explicit lateral water/salt/momentum exchange, or a small horizontal mesh with multiple layers. The existing prototype does not resolve transverse momentum, Coriolis-driven lateral circulation or headland gyres. A single stack cannot represent simultaneous north/south residual counterflow. Elias and Hansen report stronger ebb-dominant flow on the deeper northern side and smaller flood-dominant transport on the southern margin ([USGS, 2013](https://www.usgs.gov/publications/understanding-processes-controlling-sediment-transports-mouth-a-highly-energetic-inlet)); Erikson et al. also document cross-channel steering and eddies ([USGS-hosted primary paper](https://ca.water.usgs.gov/pubs/2013/EriksonEtAl2013.pdf)). These findings motivate a lateral control, not a prescribed fitted circulation pattern.

## Gates before an observation-skill claim

1. **Acquire supported inputs.** Obtain both cuts' bathymetry, stage/datum ties, actual time-bracketing velocity and density profiles, atmospheric forcing and uncertainty. Resolve observation clocks, acquisition averaging, geographic reference, component basis, quality and measured versus extrapolated support. The existing Gate audit has no fully observed published-view kernel and no admitted historical crossing-hour correction series; neither can be filled by assumption.
2. **Freeze the comparison.** Declare ownership, operators, masks, initial/spin-up conditions, closures, layer/lateral candidates, refinement levels and stopping criteria before scores. Keep raw source currents, zero/simple controls and the existing native/uniform diagnostics. Any fitting uses a separate training period; the exposed February campaign cannot become proof of a tuned gain.
3. **Verify numerics and coupling.** Extend existing still-water, arrested-wedge, wind and reversing-port tests to moving/vanishing layers, density fronts and simultaneous opposing flows. Check water/scalar positivity, constant-tracer preservation, reciprocal face transfers, terminal carry, restart identity and external/internal wave behavior. Refine timestep, along-channel spacing, layers, lateral representation and coupling tolerance independently; assess momentum/energy changes with their stated source terms.
4. **Score observations and harms.** Use actual physical-depth and acquisition-support operators, full section discharge where measured, and separate north/south, ebb/flood, slack, depth and stratification panels. Retain failures, missing coverage, all transect harms and equal-profile/section weighting. Test independent dates and forcing regimes; distinguish solver error, boundary error and observation uncertainty.
5. **Consider replacement only afterward.** Require reproducible source receipts, budgets and materially useful held-out skill, with a documented unsupported-case policy. A successful diagnostic, budget closure or selected four-layer fit alone does not authorize or demonstrate production capability.
