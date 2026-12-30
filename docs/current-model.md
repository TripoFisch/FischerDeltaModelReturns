# What this version actually models

## Public map and evidence update, 27 December 2026

The [regional report cards](https://tripofisch.com/sturgeon/#section-bakeoff-release)
show gauge counts, error by quantity, matched model comparisons and
[errors by forecast day](../tools/validation/forecast_horizons/README.md).
Five regions have complete 14-day checks for at least one quantity. The
[release notes](release-next.md) carry development history. The
[experiment audit](quality/experiment-audit-20261227.md) links the decisions. The [Bay–Delta page](https://tripofisch.com/sturgeon/bay-delta/validation/?region=sf-bay-delta)
compares the Sturgeon Delta solver with DSM2. A smaller error on one
measurement does not establish better forecasts throughout the network.

The public Delta map uses only Sturgeon water, including the computed
channel elevations. DSM2 still initializes the solver, drives canal and
Bay boundary inputs and supplies an independent calculation for comparison.
The runs share forcing and warm-up inputs. The
[latest replay](../tools/validation/scorecard_20261225/thirtyfirst/)
compares ten primary and twenty repeat starts plus four short checks. Across 6–119 hours,
Sturgeon had lower error than DSM2 in 30 of 31 salt series.
Eighteen wins exceeded 5%, up from 16. At 14 records away from starting gauges
Sturgeon won 13. It beat the last reading in only 7 of 24 complete
comparisons. These historical periods overlap.

* The starting adjustments compare 25 hours of measurements with the
  same modeled hours. Grizzly Bay uses a window ending six hours
  before issue to allow for delayed readings. The lower Sacramento
  needs agreement at Hood, Walnut Grove and Georgiana Slough.
  Turner Cut and the Cross Channel include adjacent water. If the
  Vernalis salt supply is flat throughout the preceding tidal day and
  forecast, Mossdale can supply a proxy after issue.
* Old River at Highway 4 and Victoria Canal must both be valid to
  initialize the South Delta pair and use the preferred channel at
  junction 121. The Highway 4 correction tapers over 20 km along the
  connected branches of Old River. Including the parallel channel and
  the West Canal approach reduced error at Highway 4 and Bacon Island.
  Holding steady still beat both models there. The Sutter Slough
  discharge tests did not qualify for a change to the water solver.
  Antioch, Emmaton, Dutch Slough, False River, Prisoners Point, Delta
  Cross Channel, Liberty Island and Mossdale supply separate starting
  estimates on connected reaches. The two western updates stop before
  the channels join the water feeding Montezuma Slough.
* USGS First Mallard starts the marsh gradient. The preceding tide
  sets mixing along Hunter Cut and the Mallard channels as well as the
  western approach. The return of water from channel 491 remains active.
  Sparse or implausible starting data skip the corresponding change.
  Across both Mallard gauges salinity RMSE at 48–119 hours fell from
  1.14 to 1.03 PSU. DSM2 scored 3.12. The last reading scored 0.73.
* Neither Middle River nor Bacon Island supplies input. Middle River
  conductivity error was 14.21 µS/cm at 6–23 hours against 17.77 for
  DSM2. The typical range was still 14.84 of the measured 55.50.
  A fast central stream through channels 259 and 258 carried a larger
  pulse but worsened days three to five. It stays out of the forecast.

## Delta water quality and floodplain coverage in this checkout

[Sturgeon 2.1.6](release-2.1.6.md) tracks offshore input age separately
from river updates. The map can join verified adjoining water surfaces, but
a shoreline correction cannot establish the actual extent of flooding.

Check the fields and issue time in the running viewer. Sturgeon 2.1.5 adds
experimental Delta temperature and suspended sediment layers when input
and conservation checks pass. Older cycles can lack these fields. Each uses Sturgeon's
own flows. They still need independent forecast validation.

* **Temperature.** A [short-term check](../tools/validation/delta_turner_velocity_20261230/README.md)
  found that the recent temperature changes at nearby gauges can help
  over the next hour. Yesterday's change at the same time was stronger
  from three through twelve hours. These comparisons use archived
  measurements and do not establish forecast skill through day 14.
* **Sediment.** Observations use turbidity converted to estimated sediment
  concentration. A [longer warm-up with updated inputs](../tools/validation/delta_holland_remap_20261230/README.md)
  reduced the error at Holland Cut but made Rio Vista worse. That change
  remains outside the model. A private station file compares the local
  model estimate to the channel mean. Public cycles keep the mean.
  Showing suspended sediment does not establish a pollutant's fate on
  the bed. At releases without support for settling and erosion the map
  treats the pollutant as dissolved and labels this approximation.
* **Tidal currents.** [Turner Cut](../tools/validation/delta_turner_pressure_20261230/README.md)
  reversed too early. Changing the island geometry and storage reduced
  the average flow error while leaving the wrong direction on 144 of
  278 rising intervals in the October 18 replay. Those changes remain trials.
* **Floodplain.** The map follows changing water volume in modeled storage
  cells. A controlled New Hope test verified display and drawdown.
  [Historical imagery](../tools/validation/delta_flood_storage_20261230/README.md)
  shows enough uncertainty in the water boundary to affect which drainage
  calculation appears closest. Flood timing still needs field verification.

## Other waters

NOAA supplies the Bay and offshore currents. Copernicus supplies the sea off the Rhine–Meuse.
The other eight tidal networks all use Sturgeon. See the
[publication policy](format.md#model-versions-172) and
[high-flow fork evidence](../tools/validation/scorecard_20261225/twentythird/README.md).
The dated release sections below describe those earlier checkpoints.

## Sturgeon 2.1.1, 26 December 2026

This [maintenance release](release-2.1.1.md) changes packaging, the viewer and release scenarios at river splits. The field comparisons and calibration remain those of 2.1.0. The [architecture](../ARCHITECTURE.md) and [region inventory](regions/README.md) describe this source revision. Check the build and cycle time in a public viewer to identify its running version.

## Sturgeon 2.1.0, 25 December 2026

The [release summary](release-2.1.0.md) covers corrected river and tidal joins, map playback and the short-range Puget Sound station forecasts. The release tally recorded 18 green, 8 amber and 0 red results. The newest [salt and shoreline experiments](../tools/validation/scorecard_20261225/eighteenth/README.md) remain historical trials. Check the release and source fingerprint on each published forecast.

## Detailed 2.0.0 baseline

Reviewed against the source and regional settings on **18 December 2026** (Release [`v2.0.0`](release-2.0.0.md), building atop immutable [`v1.9.2`](release-1.9.2.md) at `e18262ee`, [`v1.9.1`](release-1.9.1.md) at `fdbfa7c5`, [`v1.9.0`](release-1.9.md) at `41883730`, [`v1.8.0`](release-1.8.md) at `316a28cb`, [`v1.7.0`](release-1.7.md) at `b5be1f93`, [`v1.6.1`](release-1.6.1.md) at `a63db353`, [`v1.6.0`](release-1.6.md) at `9fa11148`, [`v1.5.0`](release-1.5.md) at `e7f9698e`, [`v1.4.0`](release-1.4.md) at `74ef00c2`, and [`v1.3.0`](release-1.3.md) at `99634e0f`). This
page separates the default model, selectable alternatives and research across all **nine live watersheds** (`sf-bay-delta` with 3-layer WASM `Surface/Mean/Bed` shear dispersion & South Bay 3-regime salt-pond accounting, `rhine-meuse` at 97 junctions / 79 channels / 24 pools / 22 gates with exterior-driven `oosterschelde.roompotsluis.buiten`, `columbia`, `ny-harbor` at 38 channels / 6 pools including the Haverstraw Bay sheet & braided upper Hudson to Albany/Troy, `#5 puget-sound`, `#6 venice-lagoon`, **`#7 humboldt-bay`**, **`#8 mississippi-atchafalaya`**, and **`#9 bosporus`**), each governed by a machine-checked `environment.toml` World Contract (`fdmr_runner.environment_schema`) and zero-fallback signed observation scoring (`fdmr_runner.scorer_guard`). A feature
being present in the repository is not proof that a published cycle used it:
inspect that cycle's `index.json`, `environment.toml` contract status, model-version selection and input provenance.
Historical experiments and the 67-study `v2.0.0` program (`E1` + `C1–C150`, including `C149` opt-in deep-slot/harbour-pocket physics, ontogenetic diet shift & clam somatic growth dilution, asynchronous MOSE/Oosterscheldekering barriers, and Godfrey–Frederick classic natural streams, plus `C150` 9-region World Contract audit, Protomaps `.pmtiles` basemaps & 48-h `SaintVenant` checks for Humboldt Bay, Mississippi–Atchafalaya, and Bosporus) remain in the
[public lab notebook](https://tripofisch.com/sturgeon/lab-notebook/), [Build Your Own Model specification](https://tripofisch.com/sturgeon/build-a-model/), and plain-English [release notes](https://tripofisch.com/sturgeon/release-notes/).

## Defaults and alternatives

| Area | Default or implemented behavior | Limits and research status |
| --- | --- | --- |
| Rivers | Gauge-constrained flow interpolation with wave travel adjustments; velocity from flow/area; shear dispersion and configured transient storage | Matching the gauges is not an independent prediction. Gauge sections are not surveyed reach volumes. Causal routing, managed-water accounting and additional storage remain experiments; upper Sacramento closure and spill travel are unresolved. |
| Rain and runoff | Measured flow first, then the configured NWM storm contribution, then curve-number runoff and a triangular hydrograph where applicable | Missing rain can contribute zero with missing-hours metadata; this is an availability assumption, not an observation of no rain. GEFS collection is available, but the Bay–Delta virtual-gauge GEFS switch remains off. Soil/drainage alternatives have event-dependent regressions. |
| Delta | The public map shows Sturgeon hydraulics and transport, including represented flooded cells. | The runner still produces the DSM2 reference (`flows = "external"`). Sturgeon warms up on HYDRO water and updates the starting conductivity at Rush Ranch only. |
| Bay | Coarsened SFBOFS fields, regional discharge/quality corrections, depth means plus published layers and current views | This is a source-model-based carrier, not our own coupled 3D Bay solver. Layered display/particle views do not create density feedback in our 1D hydraulics. |
| Coast | WCOFS-derived triangular carrier, upper 100 m or full depth where shallower, source layers/views and harmonic/wind extension | The capped offshore carrier is not a full-depth ocean water budget. Source-current error, level mismatch and local continuity at the join remain unresolved. |
| Habitat and floods | Sourced habitat rules, stage categories, terrain/connected-water diagnostics and satellite comparisons where supported | Habitat scores are not catch probabilities. Gauge stage and a terrain mask are not a validated inundation forecast or surveyed levee crest. Missing depth/stage and unknown water must remain distinguishable from dry ground. |

## Particle mathematics and clocks

The network uses separate random streams for display markers and modeled
releases. In the [seeded check](../tools/validation/delta_parcel_rng_20261230/README.md)
the same spill followed the same route even as the display density and
animation time changed. This check held the water, clock and physical
step schedule fixed. It does not test accuracy against a field spill.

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

The frozen December 6 contest carrier ended December 19 at 08:00 UTC (317 of
336 hours) because its operational driver then used Pacific midnight plus
fourteen days and omitted the right-hand boundary tick. The frozen contest
snapshot remains unchanged, while `pst_end_after` and `assess_forcing`
([issue #267](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/267))
now align future Delta issuances through the actual requested UTC horizon and
record explicit per-input native horizons versus continuation assumptions
(`extend_provenance`, `repeat_last_day_provenance`). On the Bay and coastal
extensions ([issue #236](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/236)),
Days 2–14 now carry the last native subtidal residual velocity forward with
Csanady (1982) frictional-slab exponential spin-down (`carry_anomaly`), cutting
held-out vector RMSE by 4.51% on the coast and 3.58% across the Bay–Gate
panel (723,714 pairs; Lab Notebook `extension-velocity-spindown-20261208`).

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

The [native midpoint integration](../tools/validation/gate_native_midpoint/README.md)
behind the optional `hydraulic-midpoint` feature now completes all 154/154
matrix runs (`#271`, `backward_tolerance = 1e-15`, `max_iterations = 1024`),
cutting the 82,984-half-step `finite-columns` energy/work drift 4,713-fold to
`5.795e-13`. Separately, the opt-in `TransportScheme::PortSplitMinmod`
(`#282`) separates symmetric horizontal dispersion from an ULP-safe outflow-port
`minmod` step (423/423 coupled strait runs passing with machine-precision water,
salt and dye conservation), and `Block::transverse_exchange` (`#279`,
`contract/x-confluence.toml`) adds Munk and Anderson (1948) Richardson-damped
lateral mixing plus water-neutral baroclinic lock exchange across parallel
channel lanes (`port-split-and-confluence-20261208`). `DonorCell` and the
existing operational carriers remain the unchanged live defaults.

In the [Columbia bar wave and plume study](https://tripofisch.com/sturgeon/lab-notebook/columbia-barwaves-plume-c3-20261208.html)
(`#263`, `crates/fdmr-math/src/waves.rs`), linear dispersion wave shoaling
(`E c_g = const`) paired with Battjes–Janssen depth-limited breaking
(`H_s <= 0.55 h`) reduces blind 709-hour significant wave-height RMSE at
Clatsop Spit (NDBC 46243) by 25.8% (`0.630 -> 0.467 m`). Adding a collinear 1D
`Q/A` current term without directional wave-current angle `cos(theta_w - theta_u)`
over-steepened ebb waves (`RMSE 0.562 m`) and is held back; `wave_action_current_factor`
requires an explicit directional cosine. Separately, `regions/columbia/tidal.toml`
now carries the Rhine–Meuse's actual three-fortnight `manning = 0.026` (`#201`,
replacing the pre-`#153` `0.038` holdover), preserving zero degrees of freedom
fitted on the Columbia while lowering 7-gauge mean tidal RMSE (`0.0888 -> 0.0837 m`;
Astoria/Tongue Point `0.1593 -> 0.1456 m`, with a disclosed `+6.8 mm` damping
trade-off at Wauna in `multiregion-mixing-math-speedup-c1-20261208`).

## Biology side-car boundary, solver workspace and extended regime physics

Core hydraulic, transport, sediment and fate solvers (`saint_venant`,
`shallow2d`, `layered`, `sediment`, `fate`) are strictly species-, vegetation-
and calendar-blind (`#276`, `#288`). All regional organism rosters, Growing
Degree Days, hemisphere-aware `Season` and `month`, synodic `lunar_phase` and
fortnightly `spring_neap_index` (`14.77-day` clarity and inundation beats),
tidal/nocturnal Selective Tidal Stream Transport (`vertical_migration_m_s`),
and inundated floodplain canopy drag plus leaf-litter oxygen demand
(`benthic_do_demand_mg_l_day`) live exclusively inside the optional
`BioSideCar` (`crates/fdmr-math/src/biology.rs`, `python/fdmr_plugins/biology`,
`contract/x-biology.toml`). Structural biomass evolves on the slow clock while
storm scour, diurnal disturbers and tidal STST evaluate at flow-relative
cadence, crossing into hydrodynamic blocks only as pure physical numbers
(`frankstract-biosidecar-multiclock-c5-20261208`).

Additional verified physics modules available in `fdmr-math` and `fdmr_py`
(opt-in or substance-configured; default 7,795-record witnesses unchanged):

- **Zero-allocation Saint-Venant `Workspace` and `AndersonAccelerator` (`#285`):**
  `saint_venant::Workspace` and `Banded::solve_interleaved` eliminate per-step
  heap allocations inside `SaintVenant` and `saint_venant_run` with exact `0.0`
  bitwise parity at default `max_dz = 0.0, threads = 1`, alongside optional
  multi-threaded channel sweeps, Newton step damping, and Type-II Anderson
  acceleration (`2.83x` coupled baroclinic strait speedup).
- **Bank-gated river dead-zone storage (`#284`):**
  `parcel::reach_arrivals_bank_storage` restricts dead-zone trapping to
  near-bank groyne strips (`|y| >= 1 - f_b`) with detailed-balance probability
  `f_s / f_b`, preserving `(1 + beta) L / U` centroid lag while allowing core
  parcels an earlier peak (library capability; live reaches retain configured
  1-zone storage unless opted in).
- **Cold-region floating-roof ice, spills and under-ice plumes (`#273`, `#274`, `#275`):**
  `crates/fdmr-math/src/ice.rs` (`contract/x-ice.toml`) implements Sabaneev/Beltaos
  composite roughness, hydrostatic `0.90` floating-roof liquid geometry, a
  4-state seasonal cycle, cryogenic dissolved solute exclusion (`h_total / h_liquid`),
  frazil oil/particulate encapsulation (`Weathering::encapsulated` freezing
  Fingas evaporation clocks until multi-week spring breakup melt-out), and
  2-layer under-ice coastal plume physics (zero-wind lid, upside-down Ekman
  transport, inverted `0..h_keel` *stamukhi* surface barrier, and fractured
  pack-ice breakup mixing boost).
- **Two-speed dam-removal sediment and hypoxia-triggered `Hg -> MeHg` fate (`#277`, `#278`):**
  `crates/fdmr-math/src/sediment.rs` (`contract/x-sediment.toml`) separates fast
  washload fines (Partheniades erosion/deposition driving Beer–Lambert light
  extinction) from slow Meyer-Peter–Müller / Wong–Parker coarse bedload
  modulated by `delta_critical_shear_pa` and dam impoundment/removal schedules.
  `crates/fdmr-math/src/fate.rs` and `substances/substances.toml` add
  hypoxia-triggered anaerobic mercury methylation (`Part::Transformed` below
  `2.0 mg O2/L`) and `salinity::classify_estuarine_regime` for positive,
  shelf-expelled and hypersaline inverse estuaries.
- **Above-sill face aperture, top-interface wind entrainment, `LayeredScratch`, `Ri_g` braking, constancy-preserving shoal exchange, `Minmod` TVD coupled Delta advection & `BioSideCar` filtration (`v1.5.0`, `#179`, `#273`, `#293`–`#301`):**
  `layered::Block` adds `layer_aperture_above` (eliminating the `1,225x` sub-sill pocket-area opening jump across discontinuous bed steps while keeping flat-bed columns bit-identical, `C74–C75`), `set_top_wind_entrainment` (Kato–Phillips / Wu top-interface-only wind-shear pycnocline mixing leaving deep bed stratification intact, `C86, C89, C90`), `set_geometry_form_drag` + `set_form_drag_max_width` (`#293`, `#299`; disabled in `v1.5.0` Carquinez runs after `C84` proved `layer_aperture_above` + signed Golden Gate wins in `4/5` climates without form drag), zero-allocation `LayeredScratch` (`36.7%` 200-m speedup with `2e-12` state parity, `C67a`), unified `Ri_g`-braked water/salt/momentum entrainment (`set_ri_damping`), `last_port_layers` per-layer signed port ledgers, unified `tracer_conc` / `sal_of` sub-`1e-9` draining export, and `set_face_surface_keel` (`11.7 m` *stamukhi* impoundment, `C22`). `shoal::step_shoal_capacitor` and `shoal::step_shoal_fill_drain` preserve uniform-salinity constancy (`< 10^-14`) while `shoal.TransientBranchedSalinity1D` (`K_baro = 0`, Threemile crossover, plus `tvd_minmod=True` Sweby `Minmod` TVD flux-limited absorbed `SaintVenant` tidal flows, `C88`) resolves multi-day Delta flushing memory and `M2` excursion phase (`-48..-56 deg`). `thermal` adds SI `kPa` vapour-pressure heat flux and 3-regime exposed/film/submerged mudflat coupling (`#297`), `waves` adds `albertson_ebb_jet_decay` and exact intrinsic-frequency `wave_action_doppler_factor` (`#298`), and `biology::step_benthic_filter` adds seam-isolated bivalve clearance and contaminant depuration half-lives (`#294`).

## What the `v1.5.0` 14-day multi-region bakeoff (`C92`) and multi-climate holdouts (`C83–C91`) showed

Over `2026-11-23` to `2026-12-08 UTC` across `sf-bay-delta`, `columbia`, and `rhine-meuse` ([`release-1.5.md`](release-1.5.md), [`C92`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v150-last14days-all-regions-bakeoff-and-networks-c92-20261209.html), compared directly against immutable [`v1.4.0` / `C82`](release-1.4.md) and [`v1.3.0` / `C34`](release-1.3.md)):

- **Beat incumbent `v1.4.0`, `v1.3.0`, and 1D/harmonic/3D benchmarks across climates and expanded live networks:**
  1. *5-station Bay-Delta salinity across 5 climates (`C84, C88, C90`):* form-drag-free signed Golden Gate + `TransientBranchedSalinity1D(tvd_minmod=True)` driven by absorbed `SaintVenant` tidal flows cut 14-day **5-station RMSE to `2,249.2 uS/cm` (`-21.3%` vs. `v1.4.0` `2,856.5`, `-31.4%` vs. 1D `3,280.1`, `-74.6%` vs. `v1.3.0` `8,871.1`**; Benicia upper `5,983.5 uS/cm`, lower `7,280.1 uS/cm`; Rio Vista flow `r = 0.883`; Port Chicago stage `0.208 m`), cut **5-climate 4-inland RMSE to `1,295.5 uS/cm` (`-18.4%`)**, beat 1D on the **Feb 2024 flood (`1,401.6 vs. 2,131.5 uS/cm`, `-34.2%`)**, cut **Jun 2023 snowmelt to `2,281.6 uS/cm`** with `m_wind = 0.35`, and bounded Mallard `M2` phase error within `-48..-56 deg`.
  2. *34-channel Columbia River overhaul (`C92`) & `#301` CUDEM dam-tailwater thermal routing (`C85A`):* unfolding the St Helens–Lewis mainstem reversal, confining NHD Multnomah Channel to its `-1.0..-13.6 m` CUDEM thalweg past Scappoose (`+193.8 m3/s` true N flow, `150–475 m` width), splitting Grays Bay/Oneida and Puget Island (Cathlamet/Clifton), and adding 11 explicit tributaries with zero Columbia-fitted parameters (`n = 0.026`) **beat live 3D NOAA `SSCOFS` at all `4/4` Columbia stations simultaneously** (**Astoria `0.133 vs. 0.139 m`**, **Skamokawa `0.150 vs. 0.152 m`**, **Kalama `0.120 vs. 0.135 m`**, **St Helens `0.116 vs. 0.150 m`**) and cut held-out **Port Westward USGS discharge RMSE by `-87.4%` (`18,106 -> 2,274 m3/s`, `r = 0.929`**, Portland `r = 0.906`, Vancouver `r = 0.879`). Surveyed CUDEM hydraulic depth (`11.4 m`) + cloud cover solved the Aug 2023 heatwave warm bias (**`1.118 -> 0.236 °C`, `-78.9%`**), hit **`0.254 °C` in Nov 2026**, and hit **`0.251 / 0.212 °C`** on untouched Jun–Jul & Sep 2023 `20 °C` salmonid threshold crossings.
  3. *Rhine-Meuse top-interface wind entrainment (`C86, C89`) & 47-channel Netherlands expansion (`C92`):* `set_top_wind_entrainment(0.55)` finished in **`91.9 s` (`~15x` faster than `v1.3.0`)** and cut 14-day 5-station median chloride RMSE to **`412.0 mg/L` (`-21.3%` vs. `v1.4.0` `523.5`, `-26.0%` vs. 1D SOBEK `556.5`, `-34.2%` vs. `v1.3.0` `626.5`**; windy days **`265.5 mg/L`**; Willmott **`0.657`**; 5-climate mean `870.6 vs. 1,001.3 mg/L`), while expanding the live Dutch 1D network from `29` to **`47` channels** (IJsselmeer, Markermeer, Randmeren, Amsterdam-Rijnkanaal, Noordzeekanaal -> IJmuiden, Oude Rijn -> Katwijk) kept core 10-station tide RMSE identical at **`0.047 m` (`0.000` delta)**.
  4. *Central/South SF Bay tides, river-bar waves & live Freeport storm turbidity (`C82, C85B, C87C`):* Richmond stage beat live 3D `SFBOFS` by **`-37.7%` (`0.0362 vs. 0.0581 m`)**; `U = 0` wave shoaling + depth-qualified `> 80 m` buoy cascade (`46050`) scored **`0.3426 m` SF Bar (`-77.5%` vs. `v1.3.0`)** and **`0.4552 m` Columbia Bar** (`0.596 vs. 0.828 m` Jan 2024 storm); and live Freeport (`11447650`) turbidity cut Feb 2024 Mallard storm RMSE by **`-54.1%` (`30.79 -> 14.12 NTU`)**.
- **Remaining limits keeping operational Bay-Delta carriers as live defaults:** 3D `SFBOFS` still leads 1D-branch stage at Port Chicago (`0.0723 vs. 0.208 m`), NOAA Harmonics leads at Redwood City (`0.1063 vs. 0.2131 m`), ungauged Yolo Bypass storm sediment enters downstream of Freeport during `> 3,000 m³/s` floods, and multi-month Rotterdam droughts require longitudinal salt dispersion into upstream 1D river seams (`C89`).

## What Release `v1.6.0` (`C93–C98`) added: Region `#4 New York Harbor`, 4-region single-counted completeness, severe-weather proofs, and the 4-region 14-day bakeoff

Over `2026-11-23` to `2026-12-07 UTC` across all four live regions (`sf-bay-delta`, `columbia`, `rhine-meuse`, and new **`ny-harbor`**; [`release-1.6.md`](release-1.6.md), [`C98`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v160-last14days-all-4-regions-bakeoff-and-holdouts-c97-c98-20261210.html)):

- **Live Region `#4 · New York Harbor` (`regions/ny-harbor/`, 31 braided channels + 4 single-counted pools, `1.95 s`):** opens at the Brooklyn Bridge (`initial_view`), enforces non-nested watershed gauges (`01358000` Green Island includes Mohawk `01357500`), beats NOAA Operational Harmonics at held-out `8518750 The Battery` by **`-60.6%` centered (`0.0922 vs. 0.2340 m`)** and **`-63.3%` level (`0.1106 vs. 0.3016 m`; Apr 2026 holdout `0.1232 m`)**, tracks 3,476 Kill Van Kull (`n06010`) ADCP readings at **`r = 0.9451`**, and reproduces Hurricane Sandy's outer-forced `02:06 UTC` Kings Point crest (`0.0 min` error, `r = 0.9894`) and `>1.8 h` early non-tidal surge peak while excluding destroyed `8531680 Sandy Hook` (`C96D`).
- **Machine-checked 4-region completeness (`0.0 km²` double-counted watershed or storage, `C94A`):** subtracts exact 1D fairway surface areas from attached pools (`IJsselmeer 1,100.000 km²`, `Markermeer 700.000 km²`, `Zwarte Meer 17.000 km²` RWS, `Ketelmeer` TOP10NL, `Vancouver Lake 10.500 km²`, `Sturgeon Lake 13.000 km²`, `Baker Bay 44.000 km²`, `Youngs Bay 19.500 km²`, `Jamaica Bay 51.000 km²`, `Newark Bay 15.800 km²`), routes `Skipanon` directly to Warrenton, separates North vs. South SF Bay storm creeks (`+1.46 psu` 2017 South Bay freshening preserved, `C96C`), and verifies `1.398e-13` passive tracer conservation (`test_hydrographic_completeness.py`, `test_tracer_plumbing_audit.py`).
- **Discriminating field & severe-weather validations (`C94B–C97`):** DWR's Aug 2018 Suisun `SMSCG` gate replay pumped `68.3 m³/s` and cut Belden's Landing (`BDL`) EC RMSE **`-53.9%` (`3,340.8 vs. 7,247.9 uS/cm`, `r = 0.832`)**; 2013 USGS Columbia GPS drifters achieved **`+86.2%` 3-h along-channel skill (`11.7 min` bar MAE)**; zero-fit NRCS runoff won **`4/4` hidden-gauge tests**; Dutch lake pools + Afsluitdijk sluices (`62` ch + `11` pools + `10` gates) cut Kampen 2×2 RMSE **`-83.3%` (`0.068 m`)**, kept Andijk drinking water safe (`135.5 < 150 mg/L`), cut Storm Pia Maassluis RMSE `-25.8%`, and matched 3,450 Aug 2022 WUR ship CTD points at **`r = 0.873` (`10 psu` toe `-1.23 km` vs. 1D `-7.75 km`)**; and the 55-channel Columbia network cut Port Westward (`1,952.0 m³/s`, `r = 0.940`; Nov 2021 AR `1,490.6`; Apr 2026 `1,202.2`) & Vancouver (`399.9 m³/s`) flow errors and slashed Kalama/St Helens high-water timing lag from `96/64 min` to **`15.6/17.4 min`** (with `1.8–3.5 cm` centered tide damping under un-retuned `n = 0.026`).

## What Releases `v1.6.1` (`C99`) and `v1.7.0` (`C100–C105`) added: 2-hour `Maeslantkering` sinking, monotone `P1` wedge profiles, standing 3-era Dairy Creek hydraulics, independent Jan 2024 NY storm & persistence audit, Delta branch storage accounting, and basemap water-lane alignment

Over `2026-11-23` to `2026-12-07 UTC` and paired field/storm validations ([`release-1.6.1.md`](release-1.6.1.md), [`release-1.7.md`](release-1.7.md), [`C104`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v170-last14days-all-4-regions-bakeoff-and-plumbing-audit-c104-20261210.html)):

- **New York Harbor (`31` ch + `5` pools incl. `Hackensack Meadowlands`, `1.80 s`, `C102, C104, C105A–B`):** frozen-model independent **Jan 13–14, 2024 extratropical storm** beat NOAA Harmonics by **`-74.1%` at The Battery (`0.1260 vs. 0.4873 m`, crest `+3.3 cm`)** and **`-68.1%` at Bergen Point (`0.1627 vs. 0.5098 m`, crest `+7.4 cm`)** while scoring **`0.0634 m` (`r = 0.9972`) at `USGS 01407081 Keansburg`** and **`0.1765 m` (`+5.4 cm` crest) at Newark/Hackensack**; 14-day Battery tide held **`0.0930 m` centered (`-60.3%`)**; zero-parameter 2D CUDEM compound conveyance (`max |int u dA - Q| = 4.5e-13 m³/s`) cut Kill Van Kull (`n06010`, `sec[7]`) ADCP RMSE to **`0.185 m/s` (`-40.7%`, ebb `0.412 vs. 0.452 m/s`)** while local `Q/A` matched Newark Bay Entrance LB 18 (`n07010`, `sec[1]`) RMS within **`6 mm/s` (`0.204 vs. 0.210 m/s`, `0.158 m/s` RMSE)** and diagnosed 2D lateral bend-shoulder ebb lee sheltering (`0.106 vs. 0.298 m/s`); day-clustered (`n = 14` days) `+6/+12/+24 h` Battery forecasts matched zero-cost local Battery gauge-residual persistence (`-1.55 ± 1.29 cm` at `+6 h`, `+12.8%` vs. raw / `+2.3%` vs. damped at `+24 h`), establishing that beating local gauge persistence requires offshore storm-surge forecasts; and `C102B` separately pinpointed Hurricane Sandy's `-28 cm / +24 min` 1D ESE wind-funneling deficit at `USGS 01406710 South Amboy`.
- **Rhine-Meuse (`62` ch + `11` pools + `11` gates, `6.85 s`, `C103, C104`):** 2-hour progressive `Maeslantkering` ballasting (`sink_duration_s = 7200 s`, `58.57M m³` admitted) + KNMI `15.97 m/s` 1D wind setup (`+7.3 cm`) closed Storm Pia's Rotterdam Boerengat peak deficit from `-60.3 cm` to **`-2.9 cm` (`+2.411 vs. +2.440 m NAP`, `-95.2%` peak error; Vlaardingen `+2.9 cm`, Dordrecht `-4.4 cm`, Maassluis RMSE `-33.3%` to `0.096 m`)**; and Van Leer-limited `sample_p1_profile` halved 24-h Aug 2022 `mdt_bot` mooring RMSE (**`6.60 -> 3.27 psu`**) and cut 62-ch 5-station chloride RMSE to **`470.5 mg/L` (`-15.6%` vs. 62-ch 1D `557.5 mg/L`)** in Nov 2026 and **`-25.4%` (`1,183 -> 882 mg/L`; calm `-35.6%` `751 vs. 920` 1D)** in Oct 2022 drought.
- **Columbia (`55` ch + `4` pools + `2` standing culverts, `23.7 s`, `C101, C104`) & SF Bay-Delta (`C100, C104, C105C`):** basemap-aligned `.pmtiles` water-lane centerlines (`93.9%–95.1%` polygon coverage) + standing `DatedCulvert` (`[1.0, ...]`, `Shape::Pipe` twin 12-ft pipes `37.14 m³/s` at `1.77 m/s`, Reeder Rd weir, 2018 bridge `119.5 m³/s` at `1.55 m/s` on surveyed `6–38 m` Dairy Creek) cut 14-day held-out **Port Westward flow RMSE another `-28.1%` (`1,952.0 -> 1,403.7 m³/s`, `r = 0.9820`)** and **Vancouver `-11.1%` (`355.6 m³/s`, `r = 0.9165`)** and proved **`7/10` (`+27.5%`) at `2.0 h` -> `8/10` (`+53.1%` track / `+72.1%` deploy) at `3.0 h`** 2D Euclidean GPS drifter skill. On SF Bay-Delta, unified 16-channel storage accounting (`C105C`) traced excess tidal prism to oversized `Cache/Liberty` (`46.8 -> 21.6 km²`) and `Threemile` (`380 -> 195 m`, **cutting Threemile flow RMSE `-67.8%` `946.9 -> 304.7 m³/s`** and recovering `97.1%` Mallard `M2` at frozen `k_scale = 1.0, sv_gain = 1.0`), Carquinez 5-pt CUDEM trench + `P1` cut Nov Benicia upper/lower RMSE **`-19.1% / -12.0%` (`5,525 / 7,181 uS/cm`)**, and NRCS first-flush + shoal fluff cut Feb 2024 AR Mallard mud RMSE **`-34.4%` (`15.49 NTU`)**.

## What Release `v1.8.0` (`C106–C118`) added: `21.2×` `O(N)` implicit fine-grid diffusion, `CohortBioaccumulator`, 18-case bioaccumulation & pollution-transport benchmarks, and cross-year/cross-spill generalizations

Over `2026-11-23` to `2026-12-07 UTC` and 18 historical/field pollution & bioaccumulation datasets ([`release-1.8.md`](release-1.8.md), [`C118`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v180-last14days-all-4-regions-and-bio-pollution-bakeoff-c118-20261210.html)):

- **`O(N)` implicit fine-grid channel diffusion (`python/fdmr_plugins/transport/__init__.py`) & cross-year Missouri River generalization (`C112, C116D, C117D, C118`):** `Transport(..., diffusion="implicit")` solves banded-tridiagonal backward-Euler M-matrix diffusion inside each advective substep, accelerating `dx = 25 m` river dispersion **`21.2×` (`22.98 -> 1.08 s`, `0.00013 ppb` max difference)** with `0.000%` numerical variance share; on Hugo Fischer's 1967 Missouri River study, shipping Deng transverse mixing + upstream bend shift cut reserved Blair Sections `6–10` plume-width MAE by **`-84.1%` (`51.26 -> 8.14 ft`)**; and freezing the 1967 dispersion ratio (`0.1145 × fischer_k`) with independent USACE warm dune roughness (`n = 0.0248`) + Rhodamine BA sorption predicted **October 1966** Plattsmouth arrival within **`+1.09 h` (vs. `-4.97 h` plane-bed)** and mass recovery to **`69.3% vs. 69.5%` obs**, then improved **sealed December 1966 winter low flow (`16,200 cfs`)** to **`91.6% / 89.9%` vs. `91.0% / 89.0%` obs**.
- **Age-structured `CohortBioaccumulator` (`python/fdmr_plugins/biology/cohorts.py`), North Bay clam Se & White Sturgeon (`C107, C113, C114C, C116A–B, C117A–B`):** on ELA Lake 658's sealed `2008–2015` recovery, cohort growth + unspiked recruitment cut RMSE by **`-82.5%` vs. equilibrium BAF (`17.21 vs. 98.09 ng/g`)**, decomposed Northern Pike (`85.0%` decline) vs. benthic Lake Whitefish (`22.4%`) into `40.0 pp` sediment-prey memory + `22.6 pp` cohort longevity, and beat population-fitted 2-pool clearance (`f_fast = 0.95`) by **`-53.4%` (`38.06 vs. 81.72 ng/g`)** across `n = 18` recaptured adult pike; promoted `Potamocorbula` kinetics (`IR = 0.68`, `ke = 0.029`) cut reserved post-$t_0$ **`2019–2020` RMP clam holdout RMSE `-81.3%` (`8.886 -> 3.185 -> 1.659 uS/g` with algae/sediment split)** and unlocked **White Sturgeon muscle Se `-21.7%` (`3.380 -> 2.647 ug/g`)** with `0` module seam violations.
- **Cross-spill sentinel mussel transfer (`2007` *Cosco Busan* -> blind `2009` *Dubai Star*), 3-label mud/`MeHg` provenance & Cases 2–18 (`C106, C108–C111, C114–C117`):** wind drift hit **`9/9` surveyed *Cosco Busan* sectors (`0.0 kg` clean FP)**, storm wave-shear scour proved mandatory for `Dec -> Jan` mussel rebound, and 100% frozen 2007 kinetics predicted blind **Oct 2009 *M/T Dubai Star*** mussel revisits to **`1.636 ug/g` RMSE** across 5 non-timber sites while flagging Ballena Bay's washed-up timber (`16%` alkyl PAH) as pyrogenic; 3-label provenance attributed Feb 2024 AR Mallard mud (`r = 0.086 -> 0.519`) to `56.1%` fresh Storm-2 washload + `42.2%` pre-Storm-1 mud + `1.7%` Storm-1 fluff, and receding Yolo Bypass `MeHg` (`98.8%` `THg` trapped vs. `3.28×` `MeHg` exported) to **`90.71%` in-situ anoxic methylation** (`3.18e-12 g` closure).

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
