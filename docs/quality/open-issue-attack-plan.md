# Open-issue attack plan

Reviewed 4 December 2026 UTC (3 December Pacific): all **43 open issues** in
TripoFisch/FischerDeltaModelReturns, excluding pull requests. This is a work
plan against the issue bodies and repository evidence, not a claim that all
older issue comments have been reconciled. An issue remains open until its
remaining acceptance criteria have evidence, even where its headline feature
has shipped. Push and deployment are already authorized; scientific promotion
still requires the stated checks.

## What should lead

Update, December 4 Pacific: [new experiments and decisions](quality-followup-20261204.md)
now provide frozen-competitor capture, three-region short-lead scoring, a
soil-storage transfer improvement with unresolved volume/peak losses, local
Freeport attribution and full-mass tracer diagnostics. The actual coastal
radar comparison has recovered. These results narrow the work below; they do
not close the 14-day skill, historical spill replay or regional transport gates.

The subsequent [soil, operations and transport round](physical-storage-and-transport.md)
retains conservative drainage and constituent-conversion components, audits
the regulated Dry Creek catchment, and measures signed Sacramento bypass
terms. Its gains and transfer failures are reported together. Verified
conservation, units and state repairs can be retained without an immediate
aggregate score gain; uncertain regional pathways and coefficients still need
independent constraints before production promotion.

The next [operations, storage and initialization comparison](operations-storage-initialization.md)
tests continuous drainage carry, measured-stage Sacramento storage and consistent
constituent warmup. Event-specific reservoir and irrigation data remain necessary
for observed runoff closure; a numerically closed kernel cannot replace them.

The limiting factor is now demonstrable skill, not access to more compute or
more switches. The sequence is:

1. **Complete weather and preserve a fair contest.** Finish the GEFS feed and
   its availability record; compare complete forcing against the existing
   missing-weather fallback, observations and persistence. Repair the Bay
   current observation outage. Keep rainfall, runoff and salinity scores
   separate: better rain does not guarantee better runoff or EC.
2. **Close the Sacramento water and tracer budgets.** Resolve Freeport's
   opposite response to the tributary timing changes, then score the whole
   spill curve at the Delta boundary. Geometry, reservoir operations,
   diversions, tributary timing and storage each get a separate ablation.
3. **Find a salinity correction that transfers.** The earlier September to
   November initialization gains do not survive the storm uniformly. Keep
   the prospective initialized version separate while diagnosing transport
   of spatial corrections and the interior-to-sea gradient.
4. **Generalize experiments where that removes a current bottleneck.** One
   driver-based experiment path unlocks Columbia, Rhine-Meuse and different
   physics without duplicating the entire DSM2-shaped research workflow.
5. **Add complexity where data show it is needed.** Pools and marsh storage,
   layered salt, a soil-water budget and ensemble operations come before
   learned emulator residuals, full offshore 3D products or backward-source
   probability maps.

Current evidence: [river and salinity comparisons](river-budget-and-salinity-events.md),
[rainfall audit](recent-storm-weather-audit.md),
[runoff diagnostics](../../tools/validation/storm_runoff/README.md), and
[compute setup](../../runner/compute/README.md). These reports distinguish
historical reconstructions from actual issued forecasts.

The completed [GEFS experiment](../../tools/validation/gefs_weather/README.md)
does not pass promotion: its second-week rain and CN runoff are worse in the
tested event, including a separate sensitivity that removes the original
daily-rain bucket's future-valid-time leakage. Collection proceeds; production
forcing stays disabled. The [salinity sensitivity tests](../../tools/validation/assimilation/README.md)
also reject simply weakening initialization or halving its observation window.
Those negative results make the physical runoff and transported-increment
diagnoses higher priority than turning on more forecast inputs.

For #225, further emulator training-year expansion is explicitly deferred
until the own-solver runoff/salt-transport gate passes. Preserve the existing
archive now. Before adding years, inventory full input coverage and freeze a
wet/dry training/evaluation split; previously scored or used years must be
labelled as reused evidence. Generating more runs from a known failing
physical response would enlarge the archive without establishing transfer.

## Work packages and gates

| Order | Bounded package | Deliverable and promotion gate |
|---|---|---|
| A | Weather completion and storm diagnosis | One coherent 31-member GEFS issue, source/capture/import times, no missing-to-zero relabelling, complete day-14 support and outage fallback. Score rain coverage and error separately from memberwise runoff. Diagnose existing CN errors before adding soil parameters. |
| A | Matched forecast contest, #236/#132/#214/#237 | Save forecasts at issuance. Match origin, lead, station, depth, datum, parameter and valid-time mask. Compare ours free/initialized, raw relevant source models, persistence and suitable tide/seasonal baselines. Publish coverage and failures as well as scores. Restore coastal radar on actual requested dates. |
| B | Sacramento-to-Delta ledger, #236 | Paired input/output volume, storage and residual with coverage; separate wave timing from water/solute travel. Preserve old-section assumptions. A Verona improvement cannot justify a Freeport regression. Require improvements on independent pulse and storm windows before changing live routing. |
| B | Salinity transport diagnosis, #214/#223/#222 | Trace the initial correction through identical water/boundaries; separate initial-state error, boundary gradient, flow/geometry and numerical dispersion. Fixed alternatives must improve both relative and absolute error without unacceptable station/lead regressions. Keep a genuinely new prospective ledger. |
| B | First Sacramento spill benchmark, #169/#200/#132 | Full conservative arrival curve at the river/Delta handoff, mass recovery, early arrival, centroid, peak, width and tail; mesh/time/particle convergence. Compare independent tracer datasets and methods. No bend multiplier fitted to one peak. |
| C | Generic experiment driver, #207 then #209/#208/#223/#210 | Reproduce the current DSM2 experiment unchanged, then execute and score a Rhine-Meuse or Columbia window through the same interface. Preserve source identities and deterministic artifact receipts. Migrate a caller at a time. |
| C | Flooded storage and geometry, #158/#228/#227 | Whole-network Jones Tract or documented marsh event with measured stage, volume and EC. Independently constrain geometry before fitting a breach coefficient. Dry-cell optimization must reproduce wetting/drying and constituent mass. |
| C | Columbia skill ladder, #217/#218/#219 then #215/#216 | Held-out hydraulic scorecard and geometry/tributary timing first; issue-stamped NWRFC flow with its actual horizon; bounded SSCOFS extraction; then independent salinity validation and any justified layered block. |
| D | Rhine-Meuse boundaries and layers, #204/#203/#226/#148/#201 | Reconcile deployed North Sea access; compare Vlissingen boundary choice on matched withheld stations; re-run wedge tests on the current network and document roughness provenance. Canal/lake expansion waits for observed boundaries. |
| D | Emulator and advanced products, #224/#206/#112/#196 | Train only on validated own-solver runs; retain a separate validation set. Larger models must beat current forms and strong baselines at a measured operating cost. Probability products require calibration, not merely a cloud of particles. |

Packages A and B can overlap. On the shared compute container, use at most
two bounded work slots: reserve one for weather collection and one for
research when the standing weather feed is enabled. A second research slot
requires pausing weather collection and checking that no collector is active.
Retain the agreed 8 logical CPUs/32 GiB container limit. Do not launch the
whole backlog simultaneously.

### What counts as a win

* **Hydraulics:** volume error and unexplained residual, RMSE/MAE and bias,
  arrival/peak/recession timing, tidal amplitude and phase. Report paired
  station/lead coverage and measurement/datum uncertainty. A gap cannot be
  interpreted as a zero or a complete event tail.
* **Salinity/temperature:** absolute and relative error, bias, station and
  lead breakdowns, surface/bed distinction and event dependence. Do not hide
  a worse absolute storm error behind an improved relative average.
* **Probabilistic outlooks:** CRPS and skill relative to an ensemble baseline,
  interval coverage and width, reliability of defined exceedances and event
  timing. Preserve spatial and temporal coherence. GEFS weather members do
  not by themselves represent uncertain operations, initial conditions or
  structural error; arbitrary pairing to hydrologic ensemble member numbers
  does not create a coherent joint ensemble.
* **Scientific transfer:** separate calibration from evaluation by event and
  reach, freeze candidate choices before scores, retain all failed trials,
  and use uncertainty across events rather than treating hourly samples as
  independent. The existing reused windows are diagnostic evidence, not an
  untouched holdout. Reserve fresh prospective origins.
* **Operations:** deterministic input hashes, exact code revision, bounded
  runtime/memory, truthful stale/missing states, failed-compute fallback and
  recovery. Passing an implementation test establishes behavior, not skill.

There is no universal NSE or percentage cutoff that certifies every river,
tidal current, EC forecast and spill. Set tolerances for the intended decision
and observed uncertainty before each contest. Publish raw model scores and
relative skill, not a single cross-region league table with incompatible masks.

## Every open issue

The ordering below is by dependency and value, not issue number. “Audit”
means verify the residual before closing; “blocked” identifies a concrete
data dependency, not a reason to stop unrelated work.

| Issue | Present position | Next action and evidence needed to close |
|---|---|---|
| [#236](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/236) Validated 14-day outlook | Active umbrella; collection, retrospective tests and compute exist. Forecast skill is not established by those alone. | Track weather, Sacramento budget, initialized EC, matched contest and coherent ensembles as distinct gates. Close only with prospective lead-resolved comparisons and calibrated uncertainty. |
| [#237](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/237) Coastal radar 404s | Observation reliability; high priority for Bay current comparisons. | Preserve bounded response/error evidence, verify dataset/date-specific requests and an equivalent mirror if needed. Recover real missing requested periods; a successful root URL probe or cached file is not recovery. |
| [#132](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/132) Long hindcasts and benchmarks | Several benchmarks exist; long-period coverage and outside review remain. | Consolidate matched scorecards, wet/dry/storm strata, numerical convergence and independent tracer cases. Publish known failures and arrange expert review after the evidence package is reproducible. |
| [#214](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/214) Initialized salinity version | Initialization helps several reused windows; storm absolute error regresses. | Keep a separate shadow version and prospective ledger. Diagnose spatial increment transport; no promotion on aggregate historical gains alone. |
| [#199](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/199) Empty parameter documentation | Small correctness audit. | Fail loudly on Git inventory failure or an empty source inventory before writing. Regression test that the existing page survives the failure. |
| [#225](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/225) Preserve emulator training runs | Preservation, explicit `--drop`, tests and README are implemented. | Closure candidate with the additional-year deferral recorded above; preserve archived examples when source folders disappear. Own-solver training expansion remains under #206. |
| [#227](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/227) Publish own EC/flooded geometry | Publication shipped. A never-wet block uses scalar broadcasts, fixing New Hope's wasted full history; first wetting allocates a full history and does not compact after drying. | Separate completed publication/never-wet optimization from literal sparse wet-interval storage. Require wetting/drying/rewetting parity, mass and memory evidence for further compaction. Existing dry replays do not validate flood-event skill. |
| [#109](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/109) Compute offload | Research queue, verified bundles and measured resource isolation exist. Original scope also includes a nightly published Bay tracer product. | Reconcile implemented SSH transport with the earlier proposed pull interface. Add the first published-format nightly job, age/missing state, compute-down live-cycle test and runtime/peak-memory receipt. Infrastructure alone does not close it. |
| [#222](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/222) Bay salinity seam diagnostic | Small diagnostic with direct model-order value. | Publish hourly surface/bed mismatch at the seam beside Ri_E, with datum/depth/source labels and shared valid times. Use it to decide where layering is necessary. |
| [#200](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/200) Low-flow pools | Dye tests expose missing reach storage; a fitted constant does not transfer across flow. | Constrain reach volume and pools from geometry; compare storage/exchange variants on independent flows. Include recession mass and travel-time distributions, not only peak timing. |
| [#169](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/169) 2005 Mossdale comparison | Source audit: June2005 report simulates seven24h releases in water years2000/2001; these are not observed2005 dye experiments. | Reconstruct historical/shifted tides, releases, exports and gate operations, then compare ours with original model passage fractions on common support. Keep this model intercomparison separate from observed Maryland/Willamette tracer curves. |
| [#221](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/221) Per-element laws | Architecture for targeted 2D/dispersion improvements; not a reason for universal model complexity. | Demonstrate one carved block with its own law, conservative interfaces and a measured advantage on a named failing reach. Include a zero-change equivalence test. |
| [#158](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/158) Jones Tract 2004 | Isolated filling test exists; whole-Delta validation remains. | Reproduce breach dates and run coupled water/EC. Score VIC/CLC EC, ANH/BAC/RRI stage, interior tide and daily inflow. If the coefficient is calibrated here, reserve another event for validation. |
| [#228](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/228) Bay marshes/ponds/tidal prism | Potentially material missing storage and exchange. | Build dated, sourced connectivity and elevation-volume relationships. Quantify prism/current/salinity change against observations, including uncertainty in restored/closed connections. |
| [#207](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/207) Generic experiments | Enabling platform dependency. | Add driver experiment entry, preserve DSM2 reproducibility and demonstrate a non-DSM2 scored historical window from configuration. |
| [#209](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/209) Generic trials | Depends on driver experiment capability. | Dispatch trials through reach drivers; keep the same frozen input/score contract for network and field reaches. |
| [#208](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/208) Generic what-ifs | Law swaps/breaches still contain model-specific orchestration. | Use driver edits and generic flooded-area descriptors; prove unchanged baseline and conservative interfaces on two network kinds before removing seam exceptions. |
| [#223](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/223) General network assimilation | Core method is reusable; runner/setup remains model-shaped. | Separate station/grid/state mapping from algorithm. Test on another network after the Bay storm diagnosis, preserving held-out stations and no future-observation access. |
| [#210](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/210) General gates/flood blocks | General boundary/geometry work overlaps #208. | One sourced operation law and one conservative flood block on a second network; share descriptors rather than parallel model-specific frameworks. |
| [#211](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/211) Place-named paths | Migration/maintainability; lower immediate skill value. | Migrate names and configuration through compatibility tests and receipts after generic dispatch stabilizes. Do not combine broad renames with a physics correction. |
| [#217](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/217) Columbia held-out hydraulics | Lead Columbia work with an observation scorecard. | Use held-out flow and stage/tidal amplitude/phase where absolute datum is unavailable. Separate any licensed historical dataset review from freely usable observations. |
| [#218](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/218) Columbia geometry and tributary lags | Direct physical inputs; borrowed sections and gauge offsets remain. | Verify dikes/water masks, source replacement bathymetry and gauge-to-mouth travel. Ablate geometry and lag separately against #217. |
| [#219](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/219) NWRFC flow outlook | Useful boundary forecast; native support is shorter than 14 days. | Generic forecast interface with issue, units, horizon and missing-tail handling; compare on matched issued origins. Do not label an extended constant tail as an NWRFC forecast. |
| [#215](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/215) SSCOFS fields | Selective extraction needed; full cycles are expensive. | Bounded variable/time/area extraction with source provenance, outage behavior and measured cost. Source-model fields support comparison and boundaries, not independent truth. |
| [#216](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/216) Columbia salinity/wedge | Boundary and observation limitations precede layering. | Obtain appropriate sea salinity, carry native salinity consistently, validate against independent archived/live stations, then test layered physics where profiles warrant it. |
| [#201](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/201) Roughness provenance | The phrase “Rhine value” became stale when Rhine n changed. | Preserve the value actually tested as historical evidence, label it accurately, and rerun wedge fits on the current network. Do not silently transplant the new Rhine fitted value to Columbia. |
| [#148](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/148) North Sea field | Read-only live verification found CMEMS North Sea fields on 2,770 elements and three mouth handoffs in cycle 20261204T0615Z; the account-blocked body is stale. | Implementation closure candidate with the live receipt. Correct the separate metadata defect: the CMEMS reach still labels its mathematical flow provenance as NOAA ROMS. Field publication does not establish offshore skill. |
| [#204](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/204) Scheldt sea salinity | Clear boundary hypothesis with withheld stations. | Compare field off Vlissingen against Hoek fallback using identical periods/masks and conversion. Report Ossenisse/Terneuzen bias changes and outages; measured Hoek remains a valid separate-location check. |
| [#203](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/203) Haringvliet layers | Surface-versus-depth mismatch suggests a targeted layered block. | Score fixed closures against held-out surface/bed observations, plus salt mass and exchange, on the current network. Do not refit closures to make the layered result win. |
| [#226](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/226) Dutch canals/lakes | Boundary-data dependency. | Inventory missing observed fluxes and operations; add only connected areas whose budgets can be supported. No invented constant inflows to create apparent coverage. |
| [#205](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/205) Historical survey temperature | Existing components can produce a substantial independent scorecard. | Backfill weather and inflow temperatures including warmup, run the ten fixed windows, publish missing-source assumptions and matched scores by position/survey/area. Do not tune to the survey. |
| [#213](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/213) Own temperature assimilation | Depends on own heat transport/budget. | Implement and validate the heat budget before initializing it; match observation time/depth and prove energy/state consistency. Historical external QUAL temperature is a comparator. |
| [#212](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/212) Level assimilation | High coupling risk: level affects flows and datum matters. | Datum audit and balanced water-state update; test spurious waves, volume and downstream flow before scoring forecasts. |
| [#224](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/224) South Delta emulator | Physical-form weakness; threshold suppression is appropriate. | Add sourced Vernalis EC/lag, DICU drain salt and flow direction only after their full-model roles are checked. Beat the current form on withheld interior stations/years; do not lower the display threshold. |
| [#206](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/206) Emulator residual/gates/own runs | Depends on validated own solver and broader training archive. | Freeze training versus validation years, carry operations explicitly and route release changes. Add a bounded residual only if it beats the physical form out of sample. Subdaily/browser features come later. |
| [#159](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/159) River-join what-ifs | Release propagation is physically useful; public menu/caching is separable. | Validate conservative changed-release propagation through tributary joins and downstream gauges first. Breach widening needs its own sourced law; UI scheduling/sharing follows validated simulations. |
| [#170](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/170) Dutch Slough 1977 | Strong historical comparison; boundary/observation availability not established. | Locate raw chloride and operations, verify 1977 geometry and dates. Compare with/without barrier and observed neighboring stations; do not substitute False River geometry or attribute the whole station contrast to the barrier. |
| [#220](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/220) Last-bit virtual sections | Low priority unless it changes transport. | Demonstrate GTM outcome equivalence at practical tolerances, or exact source-compatible layout if required. Tiny area roundoff is not currently a leading physical error. |
| [#179](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/179) Own solver/adaptive wedge umbrella | Major solver/publication pieces exist; adaptive/model-order validation remains. | Reconcile remaining child acceptance criteria. Require conservative interfaces and observed advantages for each additional model order; do not close because own EC is published. |
| [#112](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/112) Offshore 3D/intake risk | Later product; compute alone does not provide validated vertical mixing. | Validate continuity-derived vertical velocity, diffusivity and well-mixed behavior, then observed profiles/exchange and calibrated risk. Nightly maps need age/failure states and a measured resource budget. |
| [#196](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/196) Backward source tracing | Research product; the proposed simple reversal needs scrutiny. | Derive a conservative adjoint/backward transport method with boundaries, variable diffusivity and source priors. A backward footprint is not automatically source probability; stochastic diffusion is not reversed by a deterministic round trip. Validate with known tracer releases before UI probabilities. |
| [#202](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/202) Substance laws awaiting sources | Several separate evidence gaps. | Read and register each source, units, range and uncertainty before adding a coefficient. Keep unsupported phosphate/denitrification/uptake/oil laws absent; wind/cloud can advance independently when fields are available. |
| [#147](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/147) Fishing checks | Outside this Bay-physics compute push; several external datasets/actions. | Keep a named data/access dependency list. No adult daily-skill claim from regional juvenile annual data. Obtain authorized records and current regulatory information before the corresponding product changes. |

## River dispersion: begin the benchmark now

The engine already contains cross-channel shear, lateral mixing, mixing
distance and optional transient storage. Its Rhine dye and Maryland dye
benchmarks are useful evidence. Their coefficients and geometry are not
automatic Sacramento validation. Flow-wave arrival also does not measure a
spill's material travel time or tail.

Use the USGS Willamette 1992–1993 tracer studies as an additional external
benchmark: they report arrival, peak and trailing-edge behavior over multiple
reaches and discharges. The related transient-storage study specifically
examines long recession curves with OTIS. These support comparing an
advection-dispersion model with an explicit storage/exchange model, then
testing transfer to an independent reach or flow.
[USGS travel and dispersion report](https://pubs.usgs.gov/wri/1995/4078/report.pdf),
[USGS transient-storage study](https://pubs.usgs.gov/publication/70023629).

Columbia work is also relevant, with limits. PNNL's Hanford MASS1 work
provides a regulated-river hydraulic example; that alone does not validate
a contaminant dispersion curve. Historical USGS Columbia tracer work
contains flow-time measurements and some dispersion data, but historical
operations, geometry and tracer decay must be reconstructed before treating
it as a modern reach benchmark.
[PNNL Hanford hydrodynamics](https://www.pnnl.gov/publications/hydrodynamic-simulation-columbia-river-hanford-reach-1940-2004),
[USGS Columbia tracer study](https://www.usgs.gov/publications/determination-columbia-river-flow-times-pasco-washington-using-radioactive-tracers).

The first comparison should retain the current Fischer/shear method, add
an explicitly parameterized storage alternative where geometry supports it,
and benchmark against the published tracer/routing method on the same data.
Report injected/recovered mass, first arrival, centroid, peak time and size,
spread, skew and a defined late-mass quantile. Mark any unobserved tail as
censored. Check numerical diffusion under grid, timestep and particle-count
changes before fitting physical dispersion.

Bend curvature and bend sequences can influence transverse shear and
secondary circulation; pools, side channels, bed exchange and floodplain
connectivity govern other parts of the distribution. Treat these as
testable mechanisms. A single “windiness” score would risk absorbing missing
geometry and storage into a coefficient that fails at a different flow.

## Near-term completion discipline

At the end of each package, publish the failing baseline, exact change,
matched numerical result, independent/diagnostic status, compute cost and
remaining limitations. Keep negative results. Close small completed issues
with their evidence; split genuinely independent residuals only with clear
acceptance criteria. Do not use issue closure count as the measure of model
improvement.
