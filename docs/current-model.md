# What this version actually models

Reviewed against the source and regional settings on **6 December 2026**. This
page separates the default model, selectable alternatives and research. A feature
being present in the repository is not proof that a published cycle used it:
inspect that cycle's `index.json`, model-version selection and input provenance.
Historical experiments and their original source snapshots remain in the
[public lab notebook](https://tripofisch.com/sturgeon/lab-notebook/).

## Defaults and alternatives

| Area | Default or implemented behavior | Limits and research status |
| --- | --- | --- |
| Rivers | Gauge-constrained flow interpolation with wave travel adjustments; velocity from flow/area; shear dispersion and configured transient storage | Matching the gauges is not an independent prediction. Gauge sections are not surveyed reach volumes. Causal routing, managed-water accounting and additional storage remain experiments; upper Sacramento closure and spill travel are unresolved. |
| Rain and runoff | Measured flow first, then the configured NWM storm contribution, then curve-number runoff and a triangular hydrograph where applicable | Missing rain can contribute zero with missing-hours metadata; this is an availability assumption, not an observation of no rain. GEFS collection is available, but the Bay–Delta virtual-gauge GEFS switch remains off. Soil/drainage alternatives have event-dependent regressions. |
| Delta | DSM2 HYDRO/QUAL remains the default (`flows = "external"`) | Our selectable solver version publishes its own hydraulics and transport, including represented flooded cells. Its transport warms up on HYDRO water, then transfers to the solver's expanded grid. Research salinity assimilation is off. This does not establish better forecasts than raw QUAL or simple baselines. |
| Bay | Coarsened SFBOFS fields, regional discharge/quality corrections, depth means plus published layers and current views | This is a source-model-based carrier, not our own coupled 3D Bay solver. Layered display/particle views do not create density feedback in our 1D hydraulics. |
| Coast | WCOFS-derived triangular carrier, upper 100 m or full depth where shallower, source layers/views and harmonic/wind extension | The capped offshore carrier is not a full-depth ocean water budget. Source-current error, level mismatch and local continuity at the join remain unresolved. |
| Habitat and floods | Sourced habitat rules, stage categories, terrain/connected-water diagnostics and satellite comparisons where supported | Habitat scores are not catch probabilities. Gauge stage and a terrain mask are not a validated inundation forecast or surveyed levee crest. Missing depth/stage and unknown water must remain distinguishable from dry ground. |

## Particle mathematics and clocks

The default internal maximum step is **60 seconds**. On a mesh, deterministic
velocity uses a spatial midpoint step with the fields held at the outer step's
midpoint. The diffusion increment is

`(grad K + K grad H / H) dt + sqrt(2 K dt) (Nx, Ny)`.

Here `H` is total wet depth and the two normal draws are independent. The drift
terms enforce the represented well-mixed condition; omitting them would give a
different model. This is still a discretization, not exact integration of a
time-varying flow. See `crates/fdmr-compute/src/mesh/mod.rs`.

The **opt-in native adaptive research path** refines only forward, nonfloating,
mean-view deterministic motion. It samples actual stage times and splits at
field knots. One midpoint step and two half steps give the local estimate
`|fine - coarse| / 3`; acceptance uses `tolerance_m * dt / 60`. The accepted
position is the two-half result. Finite/time/wet support must hold along the
walk. A physical boundary, unsupported interval or controller limit falls back
to the legacy outer step, with separate counters. Limits are 12 refinement
levels and 4,096 trials. Diffusion, storage, weathering and visits retain their
outer clocks and random draws. Display particles, floating substances and
backtraces do not use this policy. A local tolerance is not a 14-day path bound.

Shore reflection now starts at the actual contact and reflects the remaining
displacement, without the former centroid nudge. A traversal guard still limits
work; legacy traversal does not expose its own exhaustion counter. The release
does not silently increase seaward drift or change diffusivity to make dye flush.

For marsh storage, `Q = (V1 - V0) / dt`. Capture from the fixed near-mouth
volume uses `1 - exp(-Q dt / Vnear)` when filling. Drainage from the shrinking
well-mixed store uses `min(-Q dt / Vstore, 1)`, not an exponential replacement.
The pool follows prescribed mouth level, without creek momentum or lag feedback.
A released particle waits for the next outer step to move. These limits matter
when interpreting residence and timestep sensitivity.

River dead-zone switching uses the exact constant-rate **endpoint** probabilities:
with entry rate `a`, exit rate `b = a / beta` and `R = 1 - exp(-(a+b)dt)`, the
flowing-to-stored probability is `beta/(1+beta) * R`, and the reverse probability
is `1/(1+beta) * R`. This does not integrate the time spent moving within that
step. It is not a general validation of a river's actual storage coefficient.

## What crosses an interface

Parcel ownership and mass bookkeeping, numerical water-flux matching and physical
water/salt/heat coupling are different tests. Supported parcels have one owner;
unsupported phase transfers are explicitly accounted as unknown fate, not safe
export. The Gate ledger distinguishes current presence, first exit and return.
“Has been inside” includes releases initially inside and records mass at first
presence; it is not cumulative inflow across the Gate or current undecayed mass.

The production Bay/coast correction matches its reported section discharge.
That does **not** establish exact local `dH/dt + div(Hu) = 0`, identical levels,
conservative ambient constituent fluxes or valid density-driven circulation.
The seam bed depths match exactly (7.66–68.2 m in the frozen study), but levels
differ by up to 0.292 m. The 100 m cap does not explain those seam errors.
Exact hourly ledgers now show that the existing correction raises the join-cell
continuity-residual RMS about 8.3 times over the remapped source. This is a
consistency diagnostic of the represented carrier, not measured ocean-volume
loss or literal water-level drift. A divergence-free addition preserves an
existing residual; replacing the old correction is a separate experiment.
The [complete interval budget](https://tripofisch.com/sturgeon/lab-notebook/coastal-interval-water-budget-20261205.html)
retains every cell, boundary ledger and independent check.

Passing a small development screen is insufficient. The hard-constrained P2
variants pass 16 development cases but fail the complete hourly stage. At one
time and join triangle, the independent necessary gradient bounds are 2.583
times the original control maximum when adding to that control, and 2.449 when
replacing it from raw fields, both above the retained limit of two. That rejects
these representations under the engineering screen; it does not prove that
the real ocean flow is impossible. Neither variant is deployed.

The richer cubic (P3) research construction resolves all 337 hourly endpoints,
but 17 of its 336 between-hour solves return an unresolved numerical status.
A separately declared, tighter internal linear-solve refinement resolves only
four of those 17; it does not pass admission. A separately declared postmortem
independently checks the complete returned field at all 1,345 times, in float64
and decoded hi/lo form: its physical bounds pass and join-flow residual stays
below 4.3e-10 m³/s. This is a continuous spatial certificate at the declared
times, not a continuous-time proof, and does not override the numerical
convergence requirement. No candidate radar comparison, native dye integration
or production promotion is admitted. An exact interval certificate leaves only
floating-point added cell-volume residuals of about 1e-7 m³ per hour: the replacement removes the
legacy correction's extra continuity error while preserving the raw residual.
It is not a complete coupled water-budget repair. The
[cubic study](https://tripofisch.com/sturgeon/lab-notebook/coastal-join-cubic-20261205.html)
retains both the physical progress and unresolved numerical construction.

Our own transport conserves its selected EC-volume proxy on represented water.
Electrical conductance is not kilograms of dissolved salt. PSS-78 conversion
below its nominal 2–42 range is an extrapolation used by this implementation;
chemistry and observation-operator errors remain. Missing EC must stay missing
through publication, including unassigned junctions. Layer remapping preserves
its stated column integral on finite, fully supported columns; partial ROMS
columns currently renormalize finite support and can conceal missing coverage.
Neither operation certifies a fully coupled salt budget. Already transformed
caches may have lost the original missing mask; new conversion fixes do not
retroactively repair those historical records.

## Observations, history and fourteen days

Past model fields are labelled **model history**, not measured water movement.
Individual station measurements remain observations. A retrospective replay can
use revised measurements and known future boundary forcing; it is not an
as-issued forecast unless issue time and data-availability cutoffs are enforced.

The variable named `certainty` is a **hand-set display weight**. A value of one
does not mean certain or measured; 0.2 does not mean a 20% chance of being right.
The fading and parcel minimum-memory rule are retained, but are not calibrated
uncertainty intervals. A 14-day animation is a conditional outlook, not verified
14-day skill. River/weather/operation/state ensembles and independent matched
verification are still required for a probabilistic claim.

HF radar now uses bounded NDBC NCSS chunks, with an explicit ERDDAP fallback and
separate caches. Packing, units, masks and quality metadata are preserved.
Freshness means at least one finite paired vector is recent, not that the whole
map is current. The 120-second acceptance budget applies to the NDBC chunk path;
socket timeouts alone are not total-transfer deadlines. Radar samples near-surface
currents; comparing it with depth-mean transport is a different observation
operator. WCOFS may assimilate related radar, so agreement is not automatically
independent validation.

The physical Golden Gate is not the Bay/coast ownership boundary. Much water
outside the Gate still uses SFBOFS-derived Bay fields. The restored radar has
17,755 finite near-Gate vectors over 336 hours, all inside the Bay mesh and
outside the coast-owned scoring mask. A coast-only score must not be described
as a lack of observations there or as validation of that water. The separate
[Bay-owned comparison](https://tripofisch.com/sturgeon/lab-notebook/bay-nearshore-current-contest-20261205.html)
now covers 66,760 pairs. Just inside the Gate, surface-current vector RMSE is
0.495 m/s for the corrected carrier, 0.492 for remapped raw SFBOFS and 0.329
for zero current; the corrected carrier loses to zero in every declared time
block. On the separate persistence-common mask, observed 24-hour repeat is
0.192 m/s versus 0.495 for the carrier. Near-identical raw and corrected errors
mean removing the correction alone does not repair that source/operator gap.
Outside the Gate, results differ: Bay-owned Pacifica/Half Moon Bay currents
beat zero and persistence, while the small northern panel performs poorly.
These are retrospective surface-current comparisons, not observed dye transport
or independent forecast validation.

The eight repeated dye controls close all 2,688 hourly mass ledgers and match
the prior trajectories exactly. Richmond's diffusive controls have 35–36%
outside the Gate after 14 days, but only 3.49–4.08% of the released mass is in
the coastal mesh at its maximum hourly inventory. Detected exits and returns
are sampled every five minutes; current outside mass is not permanent removal.
Known terminal withdrawals are separate from ocean export and unknown support.
These surrogate releases do not reconstruct the user's exact browser click,
and no observed dye curve validates them. See the
[complete controls and support ledger](https://tripofisch.com/sturgeon/lab-notebook/coastal-dye-support-20261205.html).

The recent particle study improves some short numerical endpoints, but fixed
7.5-second stepping is closer to the 3.75-second reference than adaptive stepping
in that comparison. Long-cloud changes are small and no observed spill gain is
established. See the complete
[adaptive study](https://tripofisch.com/sturgeon/lab-notebook/particle-adaptive-stepping-20261205.html),
[coastal rejection](https://tripofisch.com/sturgeon/lab-notebook/coastal-join-compatibility-20261205.html)
and [radar restoration](https://tripofisch.com/sturgeon/lab-notebook/radar-validation-restoration-20261205.html).

## Gate profiles, river accounting and elapsed salinity verification

River-to-river discharge now includes the routed tributary mouth flow where the
join lies below the receiving river's last gauge. The Bear-to-Feather join was
previously missing from the hydraulic field although it was available for heat
mixing. Tributaries already represented by a downstream gauge are not added
again; scenarios contribute their changed mouth flow once. Missing required
mouth flow or a join beyond the final flow sample fails the receiving reach and
is reported in the cycle ledger. The [controlled replay](https://tripofisch.com/sturgeon/lab-notebook/river-handoff-repair-20261206.html)
restores 22.04 m³/s in its main April block and 7.07 m³/s in its main November
block. These are omitted-flow corrections using explicitly old geometry,
not independent Feather-mouth skill scores. The observed Sacramento budget
already included Bear and its deficit is unchanged by this repair.
The same rule also includes modelled Putah mouth flow in the Yolo field below
Woodland; Cache's contribution is already in the Woodland gauge. Putah's
seasonal impoundments and losses remain unresolved. The Delta solver's separate
boundary forcing is unchanged; this repair does not establish river/Delta
water-budget closure.

The [full February Gate comparison](https://tripofisch.com/sturgeon/lab-notebook/gate-current-followup-20261206.html)
extends the earlier single snapshot to 32 transects and 670,138 supported cells.
Native vector RMSE is 0.573 m/s versus 0.920 for zero current and 0.531 for a
predeclared depth-uniform control. Both fixed half-hour timing shifts worsen the
aggregate error. The uniform control preserves the modeled full-column mean,
not the mean over the observed subset; separate profile decomposition is needed
to diagnose vertical structure. These comparisons do not promote a uniform
velocity override or change the published carrier.

The [publication-operator ladder](https://tripofisch.com/sturgeon/lab-notebook/gate-operator-ladder-20261206.html)
then separates spatial coarsening from vertical sampling. On 660,682 common
cells, sigma-first mapping changes vector RMSE from 0.57309 to 0.55555 m/s,
but equal-profile RMSE worsens from 0.60034 to 0.60739 m/s. Requiring every
weighted donor to cover the same physical depth retains only 297,755 cells;
that smaller sample has its own matched comparisons. No complete observed
profile covers the full published mean, surface or bed kernel. The source's
2017 metric coordinates are degenerate; the experiment's explicit bridge uses
a retained grid with identical geographic nodes, connectivity and bathymetry.
Historical crossing-hour forcing was unavailable, so the published barotropic
correction is not scored here. No new Gate correction is promoted.

The [Sacramento follow-up](https://tripofisch.com/sturgeon/lab-notebook/sacramento-budget-followup-20261206.html)
retains the same five masks and old geometry. Native timestamp integration
choices barely change the November transfer deficit (about 57.57 m³/s).
Current Knights Landing gate telemetry improves the operations evidence, but
incomplete gate states, unresolved slide/flap mapping and vertical reference
prevent converting it into a qualified discharge boundary. No guessed missing
flow or storage correction is added.

The [boundary-attribution follow-up](https://tripofisch.com/sturgeon/lab-notebook/sacramento-boundary-attribution-20261206.html)
also shows that changing the shared Verona flow cannot close both adjacent
reaches: the November combined residual remains −46.240 m³/s under the old
median-storage assumption. Current primary Ridge Cut products are listed, but
their exported observations and clock/QC metadata were not obtained. This is
an unresolved acquisition task, not evidence that no measurements exist.

The [elapsed salinity verification](https://tripofisch.com/sturgeon/lab-notebook/salinity-live-verification-20261206.html)
scores unchanged pre-origin forecasts against versioned CDEC observations and
both separately frozen baseline sets. The first capture has seven common
pairs with the supplemental baselines: initialization has mixed effects and
the prior 25-hour mean wins overall. Later observations are captured separately;
the finite compute job never refits or reinitializes the forecasts.

The [observation-vintage comparison](https://tripofisch.com/sturgeon/lab-notebook/salinity-verification-update-20261206.html)
preserves that first sample and each later capture. The first expansion from
seven to nineteen pairs reverses the overall baseline ranking through twelve
new station/time pairs, with zero accepted-value revisions. Its fixed original
seven-pair score is unchanged. Subsequent reports separate expanded support,
fixed support and revised observations instead of treating a changing aggregate
as an improvement to the forecast.

The [scheduled observation arrivals](https://tripofisch.com/sturgeon/lab-notebook/salinity-arrivals-20261206.html)
now include the actual 10:05 UTC capture: 197 supplemental-baseline pairs across
all eight sites. All 172 T09 and 39 T05 pairs remain unchanged; added station/time
support changes the aggregate. MAE is 356.90 µS/cm for the free run, 377.37 for
once-initialized, 381.13 for native cadence and 229.07 for 24-hour repeat. The
native-versus-free penalty is concentrated at PCT; it is not a broad interior
change. Initialization's small early
aggregate advantage has disappeared. The original stored-baseline ANH cohort
is scored separately, and repeat also wins there. These correlated early hours
do not establish later-lead skill. Empty horizons and all harms remain visible.

The frozen hydraulic carrier ends December 19 at 08:00 UTC, supplying 317 of
the requested 336 hours from this experiment's December 6 03:00 UTC origin.
Its operational driver used Pacific midnight plus fourteen days; a later
research origin exposes the 19-hour gap. This is a carrier-clock limit, not a
finding about an external provider's forecast horizon. The frozen contest is
unchanged; [issue #267](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/267)
tracks origin-relative coverage and explicit per-source validity for future
issuances. The bounded remote observation timer continues independently of
the laptop and retains actual acquisition times and revisions.

The [T12/T13 arrival audit](../tools/validation/salinity_followup_20261206/RESULTS.md)
extends supplemental common support to 284 pairs. All 223 T11 values remain
unchanged. At the 13:00 UTC cutoff, MAE is 250.40 µS/cm for 24-hour repeat,
570.36 for free, 597.03 for native cadence and 613.09 for once initialized.
The separate original ANH cohort has 36 pairs. These additional first-day
observations strengthen the simple baseline's advantage; later leads remain
unobserved in this frozen round.

New publications from the operational Delta driver report `forecast_coverage`: the requested UTC targets,
native channel-flow and EC record axes, and actual written field-file axes.
This exposes short tails, missing intervals and padded EC without extending the
model run. The check reads shapes and headers; finite values and provider
validity remain separate, unassessed properties. Ordinary partial publications
carry a compact problem instead of failing the whole cycle. See the
[format contract](format.md) for the scope and explicit strict-call behavior.

The [Bay–Gate–coast experiment](design/gate-strait-coast.md) now has a bounded
synthetic coupling prototype. The native layered solver carries one passive
dissolved tracer and corrects a salt donor-budget defect. Python's existing
`Layered.advance` signature and return shape are preserved; its salt numerics
are corrected, so this is not a promise of identical previous results.
Each accepted port/layer transfer is applied with opposite signs to the strait
and an adjacent finite storage column. Those columns are Bay/coast test doubles,
not regional momentum models, and their matched layer identities do not provide
a general vertical remap. The [reviewed synthetic results](../tools/validation/gate_coupling_prototype/RESULTS.md)
retain the original failure and show the corrected matrix completing, with
spatial transport and timestep/Courant sensitivity still unresolved.
No real-geometry replacement, production Gate/coast capability or
observed-current improvement follows from this prototype; vertical and lateral
resolution remain separate questions.

The [transport controls](../tools/validation/gate_transport_controls/RESULTS.md)
now isolate the actual production scalar update with prescribed currents and
zero physical mixing. All 24 cases conserve water and dye and match an
independently calculated donor-cell recurrence. They also expose substantial
artificial spreading: after one reversing cycle, 48.31% of dye lies outside its
original 1 km support on the 125 m / Courant 0.002 grid, although the exact
solution returns to its starting shape. Refinement helps; smaller transport
steps at a fixed grid worsen this scheme's spreading. Three coupled replays
are byte-identical after the private kernel extraction.

The [opt-in minmod reconstruction](../tools/validation/gate_transport_candidate/RESULTS.md)
reduces that outside-support fraction from 48.31% to 25.84%, and the fraction
beyond a further 250 m buffer from 29.26% to 8.36%. All 96 prescribed-carrier
case/profile/layer groups improve against their exact transport solution.
The default remains donor cell. Unsupported ports, junction stencils, dry
layers and configured horizontal dispersion retain the complete donor update;
the two scalars choose slopes independently and use the same accepted water.

All 94 frozen coupled runs complete with closed water/salt/dye ledgers. The 42
untouched baseline runs retain 707 bitwise-identical scientific arrays. Coupled
dye retention changes markedly, but the known hydraulic timestep anomaly remains;
changed salt reconstruction also changes density-driven velocities. These are
numerical behavior comparisons, not observed accuracy gains. The scalar and
hydraulic questions remain separate tests.

Warmed public-API timing tests retain 54 balanced samples with identical
default state/port hashes and native step counts. In the two channel fixtures,
the default costs about 1–2% more and opt-in reconstruction about 39–44% more
than the untouched implementation. Junction timings are noisy and do not
support a speed claim. These are specific fixture costs, not a forecast of
whole-system throughput. The unchanged default also matches its 7,795-record
native witness with diagnostic support both excluded and compiled in.

The [hydraulic timing diagnosis](../tools/validation/gate_hydraulic_diagnostic/RESULTS.md)
identifies amplification from the sequence of pressure/continuity steps. A
predicted grid mode grows in both the coupled case and a prescribed-boundary
replay, despite individual CFL compliance and closed inventories. Equal step
partition greatly reduces the exposed error, but a predeclared changing-clock
control still grows, and substantial phase/amplitude error remains. The native
trace and retiming switch are confined to the `hydraulic-diagnostics` build
feature; production defaults are unchanged.

The separate [barotropic midpoint prototype](../tools/validation/gate_barotropic_midpoint/RESULTS.md)
preserves a common discrete energy across changing steps on fixed positive
geometry. All 30 manufactured graph cases and the oscillator pass their frozen
accounting checks; a prescribed boundary/source test closes its explicit work
ledger. Time refinement gives the expected second-order error reduction.
However, the retained coarse clocks still have final relative state errors of
0.286–1.979. Stable energy does not establish correct timing. This standalone
linear prototype changes neither native hydraulics nor production defaults;
nonlinear geometry, layered density, wetting/drying and tracer transport are
outside this experiment.

The [separate time-accuracy controls](../tools/validation/gate_midpoint_accuracy/RESULTS.md)
retain all 30 original source IDs, deduplicated by complete input identity into
21 graph experiments plus a separate oscillator. All 22 adaptive controls meet
the frozen 2.5% maximum common-time weighted state-error target; the worst is
1.60466% against the exact solution of the same spatial discretization. The
controller accepts two actual midpoint half steps and books no water or work
from rejected trials. Its integration CPU cost is 3.22 times the finer fixed
control's cost across this cohort. This global error norm is not a pointwise
velocity/level guarantee, and the single-run cost is not a system benchmark.
Spatial dispersion, nonlinear changing geometry, stratification, wet/dry
limiting and real Bay/coast coupling remain unvalidated. The result advances
the standalone numerical prototype; it does not change native hydraulics or
establish observed Gate skill.

The subsequent [native midpoint integration](../tools/validation/gate_native_midpoint/README.md)
is an ongoing experiment behind the optional `hydraulic-midpoint` feature.
Its separate native entrypoint admits fixed-reference rectangular, wet,
homogeneous single-layer pressure/continuity and passive donor-cell transport.
Full and two-half trials are private; accepted water amounts are shared with
native continuity, scalars and ports. Unsupported physics is refused. The
numerical/dye comparison remains under verification at the laptop handoff;
production settings and the existing observed-current conclusions are unchanged.

The [Columbia coast, bar-wave and habitat plan](design/columbia-coast-waves-habitat.md)
extends the same conservation contracts to estuary outflow, plume return and a
wave–current experiment, using SSCOFS as a model comparator. Regional fish
habitat and catch-effort validation will reuse the existing fishing interface.
These are scoped workstreams, not new published wave or fishing forecasts.

## Regional water support

The [regional domain repair](../tools/validation/regional_domain_repair/RESULTS.md)
corrects Rhine sea wetness using the provider's explicit binary mask. It removes
757 unsupported nodes while preserving all fields at common supported nodes
over 169 retained hours. Columbia and Rhine ambient-symbol placement separately
use reviewed cartographic water polygons; hydraulic widths and tracer state
remain unchanged.

The correct Rhine domain exposes missing Nieuwe Waterweg, Hartelkanaal and
Western Scheldt handoffs. These now carry unsupported-interface metadata and
degraded status; outward parcels are counted as leaving the network, not arriving
in the sea mesh. [Issue #148](https://github.com/tripofisch/FischerDeltaModelReturns/issues/148)
tracks the remaining interface geometry and validation. The Cowlitz already
supplies measured inflow at its mouth, but this display correction adds no
upstream routing or backwater physics. No regional forecast skill is claimed.

## Navigation

The model editor keeps its map, forecast-results, Sturgeon home and help links
outside the map and editing panes, so opening a block or switching to a schematic
does not hide the way back. Regional reading pages, editor, help and results
preserve the deployment region, including explicit `index.html` addresses.
The website's architecture levels switch in place with keyboard controls and
deep links; its Status box summarizes each water regime. Detailed experimental
results remain in the lab notebook linked from Sturgeon home.

## Maintaining the description

The mathematical register and generated pages name implementations and checks;
they do not assert every named observational check passed. Update registry prose
when behavior changes, regenerate the relevant `tools/*_doc.py` outputs, and
review the assumptions, help, format and contract pages. The static website's
math and architecture prose lives separately in
`TripoFisch/tripofischwebpage/site/sturgeon-content.mjs`; review it against these
same interfaces. Preserve dated experimental failures rather than rewriting them.
Merge both repositories to `main` before their respective official deployments.

The [December release audit](quality/release-audit-20261205.md) records software
correctness, measured performance, documentation changes and remaining audit limits.
