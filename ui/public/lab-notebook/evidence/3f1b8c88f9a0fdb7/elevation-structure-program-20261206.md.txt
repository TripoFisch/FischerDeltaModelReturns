# Elevation, river structures and retained pollution: implementation program

Written 6 December 2026 UTC (5 December locally), from inspection of main
`a707da24fa7cec14acabc842773dbdf1073cc95e` and the current research reports.
This is the coordinator for three focused issues, not a new solver or a claim
that their acceptance tests have passed. No runtime law, threshold or default is
changed by this document.

Implementation update, 6 December 2026 UTC: the first
[shared passive checks and SWOT provenance repair](passive-elevation-checks.md)
now have an executable three-region experiment. This addresses part of #254;
historical datum ties, full pass-time model operators, geometry/storage and
balanced state adjustment remain open. The capability table below records the
original audit baseline rather than claiming those later changes already existed.

The next useful work is to make **water level, geometry, storage and transport
agree with one another and with independent observations**. Better elevations
can expose a wrong bank, missing pool or incorrect pressure gradient; they cannot
by themselves repair momentum, operations or sediment transport. Preserve
physically justified repairs even when a short score does not improve, while
reporting physical consistency and predictive improvement as separate results.

## Issues and order of work

| Order | Deliverable and owning issue | Completion evidence |
| --- | --- | --- |
| 1 | Shared elevation/geometry observation contract and passive checks, [#254](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/254) | Executable units, datum, time, support and QC checks; timestamp-matched stage/slope/width reports in all three regions; explicit unavailable cases. |
| Parallel | Independent Gate/nearshore acoustic current evidence, [#256](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/256), under matched validation [#132](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/132) | Verified sample clocks, depths, coordinates and quality; same-support comparisons with raw source models and simple baselines, or a documented absence of usable data. |
| 2 | Channel and pool volume, travel times and operations, existing [#200](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/200) and [#236](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/236) | Independently constrained stage-volume geometry and water budgets; complete tracer arrival curves, including low-flow tails and high-flow return from storage. |
| 3 | Balanced level initialization, existing [#212](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/212) | Datum-valid innovations; explicit volume/momentum increments; held-out gauges and independent events; no unrecorded startup wave or loss of salt inventory. |
| 4 | Structures, local mixing, deposited pollutants and flood resuspension, [#255](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/255) | Distinct hydraulic, storage and sediment tests; finite bed inventories and complete phase ledgers; independently observed deposition and re-release. |
| Enabling work | Reusable structure/flood blocks [#210](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/210), locally replaceable laws [#221](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/221) | The same interface tests work on a Sacramento reach, a Rhine–Meuse reach and a Columbia/Willamette reach; no hard-coded regional correction. |

Keep the immediate coastal-conservation/current/dye experiment bounded. These
items organize the next work; they do not relax its admission gates or turn a
divergence-free velocity correction into proof of the original field's absolute
water budget. No outside review messages are part of this program.

## What exists, and what it does not establish

| Component inspected | Implemented behavior | Gap to address |
| --- | --- | --- |
| [Quantity registry](../../contract/quantities.toml), [block contract](../contract.md) | Shared level, bed level, layer thickness, area, energy head, bed stress, constituent states and fluxes; declared east/north/up velocity and inward-positive port discharge. | Extend these definitions and their executable checks; do not create a parallel Bay-only schema. A descriptor is not proof that every plugin supplies every quantity or conserves it. |
| [SWOT adapter](../../python/fdmr_adapters/swot.py), [publisher](../../python/fdmr_runner/publish.py) | Fetches `wse` and `width`, accepts `reach_q` 0 or 1, rejects worse flags, and stores values in metres. `swot_checks` compares the last 60 days' median observed width with the model width at representative flow. | The stored values do not retain the original good/suspect distinction or full uncertainty/datum metadata. There is no published pass-time WSE/slope check here. A median-width check is useful geometry screening, not dynamic level validation. |
| [River fields](../../python/fdmr_plugins/river_routing/fields.py) and publisher `segment_slopes` | Uses a sourced uniform-channel slope, or datum plus median gauge heights; missing/implausible slopes take a neighbouring segment or configured bed slope. Slope enters shear velocity and reach-scale longitudinal/lateral mixing. | Positive plausibility bounds and representative slopes are assumptions of this routing approximation. They must not reject real tidal/backwater/reverse slopes in a new dynamic validator. Routed discharge/channel geometry is not a general unsteady momentum solution. |
| [Saint-Venant solver](../../crates/fdmr-math/src/saint_venant/mod.rs), [gate laws](../../crates/fdmr-math/src/saint_venant/gate.rs), [2D shallow water](../../crates/fdmr-math/src/shallow2d.rs) | Dynamic level/momentum calculations and hydraulic opening/weir laws, including free and drowned flow, already exist. | A weir discharge law does not resolve a jet, hydraulic jump, local turbulence, air entrainment or pollutant trapping. Regional geometry, operating history and observational validation remain necessary. |
| [Flood overlays](../../python/fdmr_runner/flood.py), [builder](../../python/fdmr_runner/flood_build.py) | Gauge categories, rating-based stage for flow-only rivers, datum conversions/checks for compatible networks; land below water level is shown where supported. | The land overlay is not a connected dynamic inundation solution. Its present model-versus-gauge datum screen can also reject a genuine model error; report datum provenance separately from model skill. A rating-derived level is not an independent modeled level. |
| [Flooded ground](../../python/fdmr_plugins/flooded/ground.py), [ground builder](../../python/fdmr_runner/ground_build.py) | Ground cells, banks, network connections and dated levee/breach/repair works; solver flood blocks and mesh tidal storage have their own implementations. | The inspected ground builder directly supports USGS 3DEP and network-specific inputs; a generic name does not establish equivalent Rhine or Columbia coverage. Survey age, missing submerged beds and actual hydraulic connections need checks. |
| [Network transport](../../crates/fdmr-compute/src/network/mod.rs), [sediment support](../../crates/fdmr-compute/src/network/sediment.rs) | Supported channels settle and resuspend sediment-bound parcels. The pool branch explicitly settles and buries them, with **no pool scour**, because the supplied sediment run has no pool bed. | This is a capability/input limit, not evidence that pools cannot scour. Bed mass must remain counted; unknown scour cannot be interpreted as zero natural risk. |
| [Phase interfaces](transport-phase-interfaces.md) | Supported handoffs preserve sediment-bound phase; unsupported receiving physics records censored mass instead of silently converting it. | Bay/coast mesh transport has no sediment-bound bed compartment. Closing a dissolved-dye curve does not validate settling pollutant transport through the whole system. |
| [Fate laws](../../crates/fdmr-math/src/fate.rs) | Bulk speed/depth reaeration and constituent transformation exist. | There is no demonstrated structure-specific aeration/mixing closure. Extra oxygen or mixing must not be inferred simply because a reach is labelled a rapid. |

## One observation and geometry contract

Implement this through the existing contract and adapter/store records. The first
change should make provenance and eligibility testable without changing model
values. Keep original source units/flags alongside normalized values.

| Required information | Meaning and rejection behavior |
| --- | --- |
| Quantity and units | Separate gauge height, absolute water-surface elevation, bed/ground/crest elevation, depth below the moving surface, width, area, volume and discharge. Normalize physical lengths to m, time to s, discharge to m³/s, stress to Pa and material mass to kg; retain the source representation. |
| Reference and sign | Horizontal CRS and realization, coordinate/vector basis, vertical datum and realization/epoch, geoid/tidal transformation, axis order, chainage direction and inward/outward flux convention. A missing or unsupported transformation makes an absolute comparison unavailable, not zero-offset. |
| Spatial support | Exact point, transect, reach, footprint or raster cell; depth interval and vertical averaging operator; station-to-channel/mesh ownership; surveyed cross-section and connected banks. Do not replace a transect with a point or infer a narrow bank from a broad pixel without a declared operator. |
| Time support | UTC acquisition/sample interval and whether a value is instantaneous, averaged or accumulated; source issue, retrieval and revision times; geometry survey date and dates of works. Preserve causal availability for forecasts. |
| Quality and uncertainty | Original flags, good/suspect/degraded/bad policy, missing reasons, measurement and transformation uncertainty, support/representativeness limits. Keep correlated errors where known rather than treating nearby nodes or shared datum errors as independent samples. |
| Identity and state | Source/version/hash, processing and mapping version, model/source commit, receiving block, layer and material phase, valid range and explicit unsupported state. Archive rejected observations and counts without using them in accepted scores. |

NOAA documents uncertainty in both datum transformations and their source data;
transforming a height does not make it exact. Store the transformation used and
its applicable region/epoch, rather than fitting a vertical offset to the event
being tested. [NOAA VDatum uncertainty guidance](https://vdatum.noaa.gov/docs/est_uncertainties.html).

## Stage-first checks, then a balanced physical change

1. **Build an immutable event inventory.** Select low-flow, release, storm,
   backwater/tidal-reversal and inundation cases before scoring. Record which
   gauges were boundary inputs or assimilated. Preserve the old geometry as a
   named control; record new surveys and works as explicit alternatives.
2. **Check levels without adjusting them.** Match native sample support, datum
   and time. Report bias, RMSE, range/phase and coverage separately. A mean-removed
   tidal check remains useful where an absolute datum is unresolved, but cannot
   validate flood stage or bank clearance. At the Gate, do not force inside and
   outside sea levels equal or treat a remote coastal gauge as collocated.
3. **Check slope and available volume.** Along-water slope uses simultaneous
   levels and actual distance. For `S=(z_up-z_down)/L`, propagate the uncertainty
   and covariance of both levels; a poorly resolved slope stays uncertain.
   Compare widths/cross-sections at their observed levels and build monotone
   area/volume-versus-level curves with explicit connected and disconnected
   floodplain storage. Check geometry under changed bank/structure configurations.
4. **Close a control-volume budget.** Over the same interval verify
   `ΔV = ∫(ΣQ_in − ΣQ_out + P A − E A + returns − withdrawals)dt + ΔV_assim`.
   Count each flux once; separate missing operations and uncertain geometry from
   numerical residual. For a capped upper layer, include vertical exchange or
   declare it unavailable. A conservative added current alone cannot prove this
   absolute balance.
5. **Then test initialization or geometry repair.** Use #212 only after datum
   and support are established. Record the water, salt and momentum changes and
   the relaxation/nudging interval; compare against an unadjusted start and
   held-out stations/events. A correct water level with wrong flow/storage is not
   an accepted hydraulic state.

Water-surface gradients are part of momentum alongside inertia and friction.
A uniform-flow slope relation is not a replacement for these terms in a tidal,
backwater or rapidly changing reach. [USACE unsteady-flow momentum reference](https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.2/theoretical-basis-for-one-dimensional-and-two-dimensional-hydrodynamic-calculations/1d-unsteady-flow-hydrodynamics/momentum-equation).

## Data additions with a concrete purpose

| Data | Material use | What it cannot establish alone |
| --- | --- | --- |
| Gauge levels, surveyed datums, cross-sections, releases and structure operations | Most direct early constraints on water budget, stage, travel time, active storage and operating changes. | A bridge section need not represent pools between bridges; a discharge rating may fail under backwater or a changed control. |
| SWOT pass-time river WSE, slope and width | Spatial checks between gauges and repeated geometry/state diagnostics. Preserve reach/node assignment, pass time, quality, uncertainty and product version. Start passively. | Not hourly forcing or a complete flood hydrograph; derived discharge is not an independent direct current measurement. Existing median-width output does not provide this validation. |
| Lidar terrain, surveyed banks/levees and topobathymetry | Bank/crest exceedance, flood pathways, cross-sections and stage-volume storage. Acquire the missing geometry that controls a budget, not a higher-resolution map everywhere by default. | Hydro-flattened water surfaces are not surveyed river/creek beds. Resampling to smaller pixels does not add bed information or verify a culvert. |
| OPERA/Sentinel water classifications; suitable Landsat optical scenes | Compare wet extent at acquisition time, distinguish open water/inundated vegetation, test expansion/recession and identify places for geometry review. The existing OPERA adapter already preserves these classes and masks. | Water extent does not directly give depth, bed elevation, levee breach cause or hydraulic connection. Masked/unknown or classed non-water pixels are not automatic proof of a dry channel. |
| Soil moisture, radar rain, snow and ET | Constrain antecedent storage and runoff in the established rainfall/runoff work; test whether corrected inflows improve the downstream budget. | These do not replace surveyed banks, reservoir releases or downstream hydraulic controls. Keep their attribution separate from a geometry change. |
| Acoustic profiles, transects, sediment samples and bed surveys | Constrain vertical currents, flux, settling/scour and near-bed pollutant inventory, complementing surface radar. | Bad-QC data and extrapolated unmeasured surface/bed/bank portions cannot be treated as measured truth. |

The SWOT handbook describes reach/node WSE, slope, width, quality and uncertainty;
retain those distinctions rather than expanding the current adapter's values
without metadata. [NASA SWOT handbook, RiverSP section](https://earthdata.nasa.gov/s3fs-public/2024-06/D-109532_SWOT_UserHandbook_20240502.pdf#page=79).
USGS requires survey/processing metadata and hydroflattened topographic DEM
deliverables; submerged geometry needs a suitable bathymetric source.
[USGS lidar deliverables](https://www.usgs.gov/ngp-standards-and-specifications/lidar-base-specification-deliverables),
[USGS inland bathymetry assessment](https://pubs.usgs.gov/publication/ofr20161126).
OPERA water products provide water/inundation classifications rather than a full
hydraulic state. [NASA JPL water products](https://www.jpl.nasa.gov/go/radar-science/hydrology/water/).

## Structures, mixing and pollutant storage

Do not add a single river “windiness” factor. Separate the mechanisms that a
bend, rapid, weir and pool can affect:

- **Hydraulics first:** surveyed drop/crest, width, upstream/downstream levels,
  operation, discharge, depth, submergence, Froude number and energy head. Free
  overflow, a drowned weir, a gated opening and a natural riffle need distinct
  states. A mapped structure does not prove a hydraulic jump occurs.
- **Mixing second:** distinguish lateral/vertical homogenization near a structure
  from longitudinal spreading and a pool's residence-time distribution. Existing
  shear/lateral mixing already represents some natural channel irregularity.
  Avoid adding the same effect twice. Dissipated power can constrain a model but
  does not uniquely specify a dispersion coefficient.
- **Retained material:** settling velocity by particle class, available bed
  sediment, active-layer mass, stress-dependent erosion, burial and separately
  supported sorption/desorption. Enforce finite inventory. Pool scour is a new
  supported process to implement and validate, not a toggle from zero to a guessed
  rate. Use #200 to establish pool volume before interpreting a long tail.
- **Keep pollutant classes distinct:** dissolved tracers, floating material,
  settling/sediment-bound solids and dense liquid phases do not share one
  transport law. A heavy liquid is not automatically a settling sediment parcel.
- **Account through a later flood:** water-column decline may mean deposition,
  dilution, export or transformation. Publish current water, active bed, buried,
  shore, exported, recovered, transformed and unsupported/censored inventories
  under compatible definitions. For chemical reactions, track constituent or
  conserved-element balances as applicable; product masses need not equal the
  parent compound's mass.

Every spill comparison needs the full downstream cumulative mass and arrival
curve: first arrival, peak, spread, tail and recovery, plus bed loading where
supported. Compare quiet settling, flood resuspension and drawdown; preserve bed
state over restart and across compatible block joins. Concentration on the map
is neither total pollutant inventory nor evidence that deposited material is safe.
FHWA's guidance treats transitions, scour and hydraulic jumps as separate design
problems; it is a source for mechanism checks, not a transferable fitted mixing
coefficient. [FHWA HEC-14](https://www.fhwa.dot.gov/engineering/hydraulics/pubs/06086/hec14.pdf).

## Cross-region acceptance matrix

These are required test families, not claims of acquired observations or passing
validation. Freeze the actual sites/events, available source support and numeric
tolerances before outcomes; derive tolerances from measurement uncertainty and
numerical convergence rather than choosing a common arbitrary score threshold.

| Setting | Required cases and observations | Acceptance and existing issue |
| --- | --- | --- |
| Sacramento to Delta | Keswick/Bend through Sacramento/Freeport: independent release and storm events, measured tributaries and operations, low-flow pool storage, backwater into the Delta, wet floodplain event. | Water balance and timing with old geometry explicit; separate pressure-wave travel from tracer travel; compare whole spill curves. #200, #236. |
| Rhine–Meuse | NAP-referenced gauge/SWOT pass checks; an open Rhine branch and a controlled Meuse reach with sourced structure operations; low/high flow and free/drowned control where observed. | No transplant of Sacramento or Columbia coefficients; independent pool/mixing evidence and downstream effects. Published flood-category gaps remain gaps. #210, #221, #254, #255. |
| Columbia/Willamette | Same-datum stations plus separately scored range/phase where datum is absent; tidal discharge and tributary-to-mouth lag; geometry at islands, dikes and the Willamette coverage gap. | Reconcile CRD/NAVD88/NGVD29/tidal references explicitly; do not allow a borrowed section to masquerade as surveyed. Existing [#217](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/217) and [#218](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/218). |
| Bay marsh and floodplain | A genuinely wet event with independently observed prism/stage-volume and pass-time inundation, including restored/diked ponds and dated breaches. | Exchange and storage closure, wet/dry extent, recession and delayed pollutant return. No permanent connection inferred solely from a wet pixel. Existing [#228](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/228). |
| Bay–ocean interface | Compatible levels and current/flux observations at actual sites/depths/times, spring/neap and reversal where available; exact ownership masks. | Absolute water budget separate from correction conservation; first exit/current outside/re-entry/residence separate. Acoustic eligibility under #256; radar and dye tests retain their existing gates. |

## Code, tests and delivery boundaries

Keep the first implementation small enough to review: observation records and
validators, then one passive report in each region. Reuse existing tests and add
meaningful fixtures at the behavior boundaries; do not duplicate mathematical
laws in a second publisher or a special regional branch.

| Change | Main code seams to extend | Required regression evidence |
| --- | --- | --- |
| Source/support contract | `contract/quantities.toml`, adapter/store metadata, `fdmr_adapters/swot.py`, `fdmr_runner.publish.swot_checks` | Known datum transformation and uncertainty, wrong/absent datum refusal, source good/suspect distinction, missing/duplicate/revised passes, UTC interval and causal cutoff, vector/coordinate basis consistency. Extend `python/tests/test_swot.py` and contract tests. |
| Passive hydraulic checks | `river_routing/fields.py`, publisher observation operators, `flood.py`/`flood_build.py`, region configs | Constant-level lake at rest, signed backwater/reversal, units/chainage reversal, surface slope distinct from friction slope, rating extrapolation, inherited versus surveyed sections, stage-volume monotonicity. Reuse river/channel/flood tests. |
| Storage and level initialization | Saint-Venant and tidal-storage modules, transport initialization and interface ledgers | Closed water/salt budget, unequal steps, no negative wet volume, dry/rewet, changed bank geometry, split-versus-continuous restart, explicit assimilation increments and transients. Reuse network-pool, land-restart and interface-budget tests. |
| Structure and bed transport | `saint_venant/gate.rs`, `shallow2d.rs`, network sediment/pool state and phase handoffs | Zero head, reversal, free/drowned transition, deposition-only limit, no scour without eligible stress, finite bed supply, burial, flood re-release, all-phase restart and unsupported receiving compartment. Reuse sediment and transport-flooded tests. |

For each physical candidate, run control, hydraulics-only, storage-only and
combined variants where they isolate different mechanisms. Publish same-support
observational scores, mass/water budgets, exclusions and regional/event harms;
score neither missing observations nor censored particles as successes. Add
held-out events before selecting a default. Keep source bytes, plan, source/build
identity, reproducible results and the decision in a browser-readable lab-notebook
entry. A physics test, a historical reconstruction and a probabilistic fourteen-day
forecast are three different claims.

The public map can remain simple: channel edges, trustworthy depth/stage and
clear unknown/dry states. The underlying evidence must expose which geometry,
source, datum, law and uncertainty produced that display. Reconcile the public
methods pages when behavior changes; merge completed work to main before the
official deployment workflow.
