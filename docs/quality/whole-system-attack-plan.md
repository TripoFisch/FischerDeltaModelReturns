# Whole-system science, useful fishing, and replaceable local models

December 4, 2026. Proposed work program following PR #245; this document records
inspection and planning, not newly completed experiments or demonstrated skill.
Repository baseline: `9f15952c74c5cb134d7f72b6a3435639410c4a8e`.

## Product and scientific purpose

Preserve the existing visualization and controls. Add an optional, time-aware
fishing overlay to the same map and time controls. Build the scientific machinery
so researchers can refine a local reach, marsh, inlet or process and measure its
effects within the surrounding system. Both uses must draw on the same physical
state, provenance and experimental results.

The user's brief is **deep science underneath; ease and beauty on the surface**.
The scientific aim is connected, testable behavior from catchment and reservoir
through river, Delta, Bay and coastal ocean, including return transport. It is not
a claim that we already outperform specialist models or possess validated
fourteen-day skill. Use specialist methods and public observations as foundations
and competitors. Refine spatial and vertical resolution where evidence warrants it.

No outside messages or requests are part of this program. Use available public
data and existing authorized data; record missing evidence without inventing it.

## What inspection established

| Existing capability or result | Consequence for this plan |
|---|---|
| `docs/contract.md` already defines blocks, ports, roles, depth remapping and interval flux totals. | Implement and test the existing contract; avoid creating a competing abstraction. |
| Bay and coast correction code matches imported velocities to neighboring discharge, then blends temperature/salinity at seams. | Reversing flow is supported, but these operations do not prove conservative constituent coupling or feedback into external NOAA hydraulics. |
| Regional parcel transfers support return crossings and track bulk mass, weathering and visits. | Extend existing ingress/return tests; ocean coverage is not a new feature to build from zero. |
| Network parcels carry bound/bed flags, but `Handed` omits them; receivers initialize parcels unbound and the mesh treats parcels as dissolved. | End-to-end sediment-associated transport requires a richer state contract and receiving physics. A serialization change alone is insufficient. |
| Non-prescribed land models cannot resume through the current transport snapshot. The soil-store variant has fixed water storage. | Add complete restart state and a dynamic water budget before claiming continuous drainage closure. |
| The river diagnostic lag route preserves volume without resolving all attenuation/backwater/storage. Mainstem storage candidates still show regional regressions. | Test causal routing with independently constrained storage; retain old geometry assumptions explicitly. |
| Antietam observed final centroid is 69.30 h versus 27.76 h with bridge-velocity routing; low-flow Monocacy is 110.69 versus 56.47 h. | Numerical mass recovery alone is far from adequate spill validation. |
| Full consistent salinity initialization gave mixed absolute results and worse relative errors across the four already-used PR245 cases. | Diagnose source chemistry, inventory and transport; these four cases are development evidence, not new holdouts. |
| GEFS collection supports week two, but the tested runoff configuration failed its quality gate. | Complete forcing availability does not establish runoff or fourteen-day forecast skill. |
| `fishing.py` already publishes daily scores from salinity, temperature and season, with fishing closures also forcing zero. | Reuse environmental components but separate the closure mask from habitat suitability; subdaily feeding windows require new support and validation. |

Relevant code: `python/fdmr_runner/{bay,coast,fishing,drivers,experiment}.py`,
`python/fdmr_plugins/fvcom/correct.py`, `python/fdmr_plugins/dsm2/qual_driver.py`,
`python/fdmr_plugins/transport/land.py`, and
`crates/fdmr-compute/src/{region.rs,network/mod.rs,network/joins.rs,mesh/mod.rs}`.
The code paths are inspection findings, not evidence that every live configuration
exercises every limitation.

Two source-quality findings must enter the experiment manifests immediately:
NOAA warns of North Bay SFBOFS salinity errors after June 2025 arising from an
upstream Sacramento boundary problem; CDIP reports San Francisco Bar buoy 142
current directions on hold since October 2, 2026. Separate affected source-model
scores and exclude the held current directions from observational validation.
Assess wave measurements separately. [NOAA notice](https://tidesandcurrents.noaa.gov/ofs/sfbofs/sfbofs_info.html),
[CDIP status](https://cdip.ucsd.edu/a/status/).

## The three whole-system acceptance cases

1. **Spill:** release a conservative dissolved tracer upstream, preserve the
   complete mass-versus-time curve into the Delta, follow passage through the Bay,
   departure offshore and possible return. Include separate outside-Golden-Gate
   releases. Add floating and sediment-bound substances as distinct subsequent
   cases with their own processes and inventories.
2. **Storm:** rainfall, antecedent storage, snow where applicable, reservoir
   releases and withdrawals produce runoff and sediment; those alter river timing,
   Delta/floodplain storage, salinity, temperature, coastal plumes and habitat
   exposure. Use observed forcing for diagnosis and archived as-issued forcing
   for forecast assessment, with separate labels and scores.
3. **Fishing and environmental refuge:** follow species- and life-stage-specific
   conditions through place and time, including salinity, temperature, currents,
   and validated oxygen/turbidity inputs as they become available. Test physical
   exposure first, habitat associations second, and feeding/catch claims only with
   suitable independent evidence. Include hot/low-flow events, not only storms.

Each case produces a budget at every interface, a comparison with observations,
a comparison with appropriate alternatives, and an explanation of where errors
enter. A convincing animation is not an acceptance test.

## Parallel work packages

### A. Executable interfaces and local research sections

Turn `docs/contract.md` and `contract/quantities.toml` into enforceable adapters,
exchange ledgers and a reusable contract test suite. Reconcile the draft's stale
implementation notes with the runtime first. Every boundary package needs:

- Geometry, coordinate system, vertical datum, orientation, wet area and depth
  support; geometry source and survey date rather than only product release date.
- UTC time support, instantaneous/mean/total semantics, native forecast horizon,
  source issue and retrieval times, missing-data behavior and quality flags.
- Separate inward/outward water-volume and constituent/heat transfers over each
  interval, with consistent signs, resolved by layer and phase where modeled;
  explicit dispersive exchange. Net totals alone can hide counterflow and return.
- Explicit units and conversions. EC, limiting-conductance proxy kappa, chloride,
  practical salinity and dissolved mass cannot be silently interchanged.
- Reservoir/channel/land/bed inventories, wetting/drying state and complete restart
  information. Assimilation increments and other artificial sources enter ledgers.
- Hydraulic ownership: which side supplies level, which supplies flow, and whether
  the pair is jointly solved, iteratively coupled, or externally prescribed.
- Declared uncertainty and limitations. Existing scalar `certainty` is not a
  calibrated probability and cannot become one by relabeling it.

First implement synthetic tests for flow reversal, unequal timesteps, mismatched
layers, closed systems, repeated crossings, dry/rewet cycles and split-versus-
continuous restart. Test sediment phase state only alongside compatible receiving
physics. Preserve missing/unsupported state explicitly instead of treating it as
zero. Measure salt/heat added by present seam blending and its effect on layering.

Extend the existing editor and carve workflow, which currently supports local
values more readily than arbitrary replacement laws. The research workflow should
be: select section and event; export an immutable
boundary/initial-state package; run the existing section as baseline; attach a
replacement through an adapter; pass contract checks; replay both locally and in
the parent system; inspect local and downstream differences; export the complete
reproducible experiment. Start with one reach-storage replacement and one
flooded/layered Delta section rather than arbitrary integrations everywhere.

Distinguish three supported modes: prescribed-boundary offline experiments;
one-way nested replacements; and conservative feedback coupling where both
solvers support it. A local model that changes discharge or stage cannot be
claimed to represent system-wide effects if the parent remains frozen. Never
count the removed parent section and its replacement twice. The execution DAG is
not the physical exchange graph: tidal feedback requires cycles in the latter.
The current driver ordering rejects cyclic handoffs. An experiment entry point
alone cannot provide hydraulic feedback; use shared solver equations or an
explicit iterative coupling coordinator with convergence and conservation checks.
Test sensitivity to cut location and coupling interval, and evaluate both local
improvement and exported upstream/downstream harm.

Deliver a small reference adapter, descriptor validation, restart/export examples,
and comparison reports with parameter sources, code/data hashes and solver
settings. Resolve generic experiment dispatch (#207) with DSM2 parity first.

### B. Permanent fair contest and source reliability

Score exact matched origins, leads, stations, layers, units and observation masks.
Compare our free and corrected runs separately with raw source models, persistence,
seasonal/tidal baselines and appropriate specialist tools. Keep assimilation
observations separate from independent verification and disclose overlaps such as
WCOFS use of radar. Source outages, fallback forcing and corrected historical
observations must not silently alter the contest.

Publish bias, absolute/RMS error, event volume, timing, peaks, tails, threshold
duration and skill against the strongest available baseline. Aggregate by event,
reach and lead; do not treat every nearby cell/hour as an independent success.
Use event-level uncertainty, reliability and sharpness, CRPS/Brier scores where
appropriate, and paired regression reports. Record abstentions and missing support.

Use relevant methods from [NOAA's NOS skill-assessment standards](https://www.tidesandcurrents.noaa.gov/ofs/publications/CS_Techrpt_017_SkillAss_Standards_2003.pdf),
including tidal and event-duration assessments. Those 2003 navigation-oriented
standards are not blanket certification for ecology, spill response or week two.
Define decision-specific tolerances before inspecting candidate results.

### C. Shasta–Keswick–Sacramento–Delta water, heat and timing

Audit releases, reservoir storage, transfers, tributaries, withdrawals and downstream
gauges from public USBR/CDEC/USGS records. Reclamation computed inflow is not an
independent reservoir-closure measurement. Freshness and availability matter:
[CVO](https://www.usbr.gov/mp/cvo/) provides operations/delivery records, but currently
warns of posting delays. Private JVID records are not a prerequisite for this reach.

Compare existing routing, a causal upstream-only translation baseline, and
conservative storage/attenuation with independently constrained stage-volume
relationships. Downstream verification gauges must not also prescribe the answer.
Distinguish flood-wave speed, water-particle travel and heat travel. Test free versus
gauge-corrected heat predictions. Preserve old section geometry as an explicit
comparison while auditing newer bathymetry, banks, levees and datum.

Treat Cache Creek settling storage, Yolo floodplain/Toe Drain routing, and lateral
inflows as candidate missing processes, not automatic residual-fitting terms.
Deliver simultaneous reach budgets and full downstream hydrographs, with unknown
terms visible. Select new release, storm, recession and low-flow windows by coverage
before scoring; existing April/November windows remain diagnostic.

### D. Runoff, soil, operations and drainage

Use public-data control basins to separate natural runoff errors from unobserved
management. Audit regulation first: Dry Creek near Galt is not an unregulated
control. Start with eligible Cosumnes windows, separating snow-free and snow-affected
events, plus contrasting foothill/urban basins selected by data coverage.

Freeze a small factorial comparison of observed hourly/radar rain versus daily
forcing; finite infiltration rate; shallow/deep storage; evapotranspiration;
recharge and delayed drainage. Close continuous water budgets before optimizing
hydrograph scores. Retain physically justified state repairs even when aggregate
scores initially worsen, while reporting the worsened scores.

Use DWR [DCD](https://water.ca.gov/Library/Modeling-and-Analysis/Bay-Delta-Region-models-and-tools/DCD)
as an island-diversion/drainage/seepage model comparator, not measured contemporary
operations. Use [OpenET](https://etdata.org/) as an uncertain ET constraint, not an
observation of irrigation withdrawals. Test soil-moisture products only where they
constrain an identifiable state; the earlier SMAP/CN hypothesis did not establish
improvement. Compare NWM and strong simple alternatives under matched forcing
classes. Keep an unused event set for transfer tests.

### E. Full river spill curves and dispersion

Rebuild the segmented field benchmark on the persistent lateral-state particle
engine; retain the current resetting helper as an explicit comparator. Separate
reach active volume/velocity, lateral shear mixing, pool/side-channel storage and
bend-sequence memory. A sinuosity multiplier must not conceal missing water volume.

Use Maryland and Rhine as diagnostic evidence, acquire complete numerical
Willamette/Clackamas curves where available, and use leave-one-release/flow/reach-out
tests for transfer. Compare with [USGS OTIS](https://water.usgs.gov/software/OTIS/),
whose transport formulation includes transient storage and lateral inflow, using
the same inputs and a comparable fitting budget. Columbia/Hanford informs regulated
hydraulics; its coefficients do not transfer by assumption.

Score injected/recovered/censored mass, first arrival, travel quantiles, centroid,
peak flux, width and late tail. Do not renormalize into the observation window.
Carry the complete mass flux curve through the Delta entrance. Mossdale #169 is a
historical model comparison, not an observed 2005 dye experiment.

### F. Delta salinity, flooded storage and connected habitats

Complete composite restart first. On identical hydraulics, tag source contributions
from ocean, Sacramento, San Joaquin, eastern tributaries, drains and initial
inventory. Diagnose Middle River/Emmaton and Port Chicago separately. Compare
prescribed drainage and bounded stateful alternatives without calling assumed
operations measured. Use independent events beyond the four reused initialization
cases; retain absolute, relative, station and lead-specific regression gates.

The [DWR Monitoring Special Study](https://www.water.ca.gov/Programs/State-Water-Project/Operations-and-Maintenance/Monitoring-Special-Study)
provides public report leads on salinity/ions, circulation, depletion and structures;
raw event data availability still needs an acquisition audit. Dated DEM/bathymetry
and structure manifests must distinguish bed surveys from standing-water surfaces.

Validate filling volume/time, stage phase/range, tidal prism, inundated area and
tracer residence. Jones Tract #158 currently allows missing boundaries to fall back
to other-year calendar values and then zero: prohibit that in observational skill
claims, allowing it only in labeled sensitivity experiments. Validate a genuinely
wet event; the all-dry flooded cells in the recent salinity cases do not test wet
storage. Add layered West Delta/Suisun sections only where profile evidence supports
them, with conservative exchange at both ends.

### G. Bay, Golden Gate and near-ocean return

Instrument raw fields, remapping/coarsening, discharge correction, observation
correction, seam blending and final publication separately. Assess fluxes,
stratification and errors at each stage. Use cruise profiles, suitable current
surveys and radar with depth/assimilation-overlap controls. No independent local
drifter dataset was confirmed during this planning review; its availability remains
a stated gate rather than an assumed validation asset.

Extend existing exchange runs with outside-origin releases and longer follow-up.
Report first-entry fraction/timing, repeated-entry exposure, receptor residence,
shoreline contact and remaining/exported/decayed/censored mass separately. Existing
return exposure coefficients are not simply probabilities of re-entry. Material
leaving the regional box is outside the modeled domain, not proven permanently gone.

Compare particle transport with [NOAA GNOME](https://response.restoration.noaa.gov/gnome)
on identical environmental fields, then verify the fields independently. Test tides,
outflow and wind regimes, seam position and domain-size sensitivity. Reversed
currents plus backward diffusion do not establish calibrated source probabilities.

Compare available surface/depth-average/layered currents before committing to a
larger 3D model. Verify vertical random walks, well-mixed behavior, settling and
boundary handling; declare uncertain mixing closures. Audit spatial waves and
avoid double-counting Stokes drift where leeway already includes it. Native coastal
forecast support is much shorter than fourteen days: held terminal fields are
extrapolated scenarios, not new weather-driven forecasts.

### H. Sediment, heat, oxygen and the fishing overlay

First preserve phase identity and finite suspended/bed inventories across domains.
Then test deposition/resuspension and exchange between dissolved and sorbed
contaminants; current release-time partitioning is not ongoing sorption. Unknown
sediment inflows cannot silently count as measured zero. Compare turbidity/SSC with
site-appropriate observation models rather than a universal conversion.

Use existing river heat and historical survey-temperature machinery. Audit
freshwater oxygen-saturation formulas against salinity/pressure-aware reference
calculations such as [USGS DOTABLES](https://www.usgs.gov/tools/dotables). A modeled
spill oxygen deficit is not a validated ambient oxygen/ecosystem model. Add ambient
DO, light/food or biological processes in bounded stages with observations and
explicit reaction budgets; missing ecological inputs remain unknown.

Preserve the existing map, controls, scientific layers and custom sections.
The optional fishing overlay should offer species, area and time, with plain
language about why an area looks promising. Reuse the existing daily habitat score;
first separate its environmental/seasonal components from the regulatory closure
mask, so a closed fishing season does not imply unsuitable habitat or refuge.
Introduce finer time windows only when inputs support them. Keep habitat suitability
and an experimental feeding/activity estimate distinguishable. A relative index is
not a percentage chance of catching a fish; an unchanged daily mean cannot justify
an hourly feeding-window animation.

Test region/species/life-stage rules against held-out years, surveys and sites in
public fish observations, controlling gear, sampling effort and detection limits.
Historical rules revised using the same fish data are development fits, not
independent validation. Start with simple season/place baselines and present rules.
Public Bay Study/LTMR records are useful; exclude outreach-dependent datasets under
the present instruction. Keep current regulatory/advisory information in its own
authoritative layer, separate from habitat predictions.

Beautiful presentation means readable areas, meaningful temporal transitions,
accessible colors, and a short explanation on demand. Confidence in the physical
forecast, evidence for a species preference and evidence for feeding behavior are
different things. Do not combine them into an unjustified certainty percentage.
Users should be able to inspect the underlying fields and retain all current
controls without entering a different product.

### I. Coherent probabilistic fourteen-day outlooks

Only after forcing/state support is audited, combine weather, upstream operations,
initial-state and defensible structural uncertainty. Do not pair unrelated GEFS
and river-forecast members by numeric position or pad missing river forecasts to
336 hours without an explicit scenario model. Treat ocean boundary uncertainty
as part of the problem, not a constant hidden beyond the native source horizon.

Separate 0–3, 4–7 and 8–14 day performance. Test reliability, sharpness and skill
against climatology and strong simple alternatives, including threshold timing and
duration. Broad intervals can cover observations while being practically useless.
Archive as-issued origins prospectively and use leakage-controlled hindcasts;
seasonal/extreme-event confidence requires more independent events than a small
development suite. Publish a calibrated outlook only for variables/regions/leads
that earn it, with conditional scenarios labeled elsewhere.

## Data additions: expected value and proof required

| Addition | Mechanism it could constrain | Required comparison or limitation |
|---|---|---|
| Gauge-corrected radar/hourly rain | Local storm totals, intensity and timing | Equal runoff model, held-out storms; rainfall improvement cannot hide storage errors. |
| Reservoir releases, withdrawals, gates and storage | Causal water/heat budgets | Meaning, freshness and independent closure; computed quantities are not independent truth. |
| Bed surveys, levees, culverts and marsh connectivity | Storage, velocities and exchange | Datum/vintage audit; measured stage-volume and wet-event behavior. |
| GEFS and river ensembles | Forecast forcing uncertainty | Native horizons, dependence and calibration; full availability is not demonstrated skill. |
| Soil moisture, snow and ET | Initial storage, melt and losses | Match footprint/depth/timing; reject changes that do not constrain identifiable states. |
| Landsat/Sentinel water extent, temperature or optical products | Inundation, surface conditions and plume patterns | Product-specific cloud/glint/atmospheric QC, spatial support and revisit limitations. |
| Radar currents, cruise profiles and coastal surveys | Surface flow and vertical structure | Match depth/time; separate assimilated from independent observations. |
| Sediment, DO and fish surveys | Exposure and ecological response | Local observation relationships, effort/life-stage controls, independent periods. |

These are hypotheses about useful constraints, not claims that every product will
improve every forecast. Acquire a small overlap sample first, run a fixed comparison,
then retain, reject or defer with measured reasons. Coarse soil moisture and sparse
optical imagery are candidates for state checks, not universal hourly corrections.

## Execution on the shared compute server

There are three concurrent workers plus an integration coordinator. The nine
packages above are work queues, not nine simultaneous heavy jobs. Keep the current
shared allocation and weather collection protected; initially serialize heavy
research through the existing 1-CPU/8-GiB slot. The recent four-case salinity suite
took roughly 22 CPU-minutes and 1.2 GiB, but expanded coupled/3D runs need fresh
profiling. Cache inputs, crop fields and test short windows before long ensembles.

| Wave | Worker 1 | Worker 2 | Worker 3 | Coordinator acceptance |
|---|---|---|---|---|
| 1: trustworthy foundations | River causal baselines and public operations | Composite restart and Delta source attribution | Bay/coast stage audit and interface/phase tests | Freeze event registry, source QC and shared contract; preserve baseline parity. |
| 2: mechanisms | Persistent-state spill curves and storage | Runoff/land closure and wet-storage cases | Gate ingress/return and vertical sensitivity | Generic replay, fair competitor runs, paired scores and regression decisions. |
| 3: connected demonstrations | River heat and cross-river transfer | Delta layering/sediment/exposure | Coastal phase transport and local research adapter | Full spill/storm tests; fishing overlay built on earned fields with existing UI retained. |
| 4: forecast and transfer | Operations/river ensembles | State assimilation and habitat holdouts | Coastal uncertainty and alternate estuary | Probabilistic lead-specific verification and reproducible researcher examples. |

Baseline collection and the matched contest continue across all waves. Work on
independent preparation can overlap; shared contract/schema changes have one owner.
Use Columbia and Rhine for mechanism/software transfer with local parameters. Do
not multiply regions before the generic experiment workflow reproduces current
results. Elapsed calendar time is necessary to accumulate prospective forecast
verification; compute cannot replace it.

The first reviewable increment should contain: a frozen event/source registry;
contract and phase-state failures reproduced as tests; a continuous land restart
test; a causal Sacramento baseline; a persistent-lateral-state field comparison;
and a raw-to-published Bay seam budget. It should report which gaps were repaired,
which hypotheses failed and which cases remain unsupported. No production physics
promotion follows from documentation alone.

## What qualifies as progress

Every candidate receives two separate assessments: **physical validity** and
**predictive usefulness**. Keep verified conservation, units, state and connectivity
repairs even if short-term aggregate skill is neutral or worse; disclose the score
impact. Do not treat an attractive but uncertain physical hypothesis as a verified
repair. Operational settings still need critical station/lead guardrails.

Predeclare numerical tolerances based on solver precision and transferred inventory;
require closed synthetic systems to balance within those tolerances. For real
events, distinguish numerical closure from uncertainty in observed sources/storage.
Unknown water or salt residuals are not proof of a particular missing mechanism.

The report for each candidate includes baseline and candidate values, same sample
count/mask, event-level uncertainty, changed assumptions, local regressions, compute
cost and reproducibility receipt. Rank results as physical repair, demonstrated
held-out improvement, diagnostic-only result, or failed/unsupported hypothesis.
Never summarize this heterogeneous system as a single accuracy percentage.

## Open-issue coverage and sequencing

The read-only review found 43 open issues. Existing partial implementations and old
issue descriptions need reconciliation before closure; an open issue is not proof
that all its work is absent. This plan groups them as follows without posting edits:

| Work family | Issues | Treatment |
|---|---|---|
| Shared compute and evidence | #109, #132, #236, #237 | All waves; source reliability, contest and honest forecast support. |
| Generic research interfaces | #159, #199, #207, #208, #209, #210, #211, #223 | Generic replay first; reusable descriptors, trials and local replacement next. |
| Rivers and regulated timing | #200, #201, #217, #218, #219, #220 | Sacramento priority; Columbia tests transfer, local geometry/forecast evidence retained. |
| Delta historical/geometry/layering | #158, #169, #170, #179, #221, #222, #227, #228 | Strict boundaries and wet-case validation before larger geometry claims. |
| Assimilation and temperature | #205, #212, #213, #214 | State/budget consistency and independent events; no blanket nudging promotion. |
| Coast and source inference | #112, #196 | Forward entry/return first, then supported vertical transport and inverse inference. |
| Substances and environmental exposure | #202 | Sourced process parameters, complete phase transfer and validation. |
| Emulators | #206, #224, #225 | Retain completed archive work; expand training only after representative validated physics and residual gates. |
| Other-estuary transfer | #148, #203, #204, #215, #216, #226 | Generic drivers and boundary validation first; staged North Sea/Columbia/Rhine extensions. |
| Outreach-dependent fishing work | #147 | Defer external-contact steps; progress public-data habitat validation independently. |

## Existing evidence to retain

- [Operations, storage and initialization results](operations-storage-initialization.md)
- [Earlier physical storage and transport program](physical-storage-and-transport.md)
- [Existing issue attack plan](open-issue-attack-plan.md)
- [Matched forecast contest](../../tools/validation/matched_contest/README.md)
- [Field tracer curves](../../tools/validation/river_hydrograph/FIELD_CURVES.md)
- [Fish-history validation](../../tools/validation/fish_history/README.md)
- [Block contract](../contract.md)
- [Compute operating constraints](../../runner/compute/README.md)

This program strengthens the existing product and makes its scientific interfaces
usable and testable. Completion is demonstrated by reproducible coupled experiments
and independent scores, not by having every planned component present in a diagram.
