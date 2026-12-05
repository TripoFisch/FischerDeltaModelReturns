# Interface repairs, continuous land state, and river comparisons

December 4, 2026. First implementation tranche of the
[whole-system program](whole-system-attack-plan.md), following PR #245.
Experiments ran on the Bay compute container, serialized within one CPU and
8 GiB, with weather collection retained. No production routing settings or
viewer controls changed, and no outside messages were sent.

## What is physically better

**Parcel phase survives supported network joins.** Sediment-bound parcels no
longer silently become dissolved at handoff. Bed material remains stationary
when scour inputs are unavailable. A receiver without the required bound-phase
physics explicitly censors that mass as `unsupported_at_join`; it remains in
the ledger, and Python/WASM region stepping reports the incomplete calculation.
This is a state/conservation repair, not a new sediment-capable coastal model.
See [the supported interface contract](transport-phase-interfaces.md).

**Stateful land can continue without resetting its history.** Python transport
snapshots now include soil salt inventory, transfer accumulators, salt-balance
ratios and the window clock. Compatibility checks cover physical IDs/geometry,
time, concentration units, parameters, water inventory and schemes. Snapshot
branches are independent. The old driver rejected stateful continuation; it did
not silently reset operational runs.

On reversing synthetic flow with a pond and exchanging wet flooded cell, all
three land-law cases reproduce uninterrupted channel/land state exactly: maximum
concentration/state difference **zero**. Soil inventory residuals are at most
**2.04e-10 conductance-times-volume units**. These are numerical results, not
observed salinity improvements. Fixed soil-water volume and the existing lagged
channel-to-land exchange remain limitations. See [restart behavior](land-restart.md).

## Sacramento: useful local improvement, unresolved upstream water

The new experiment uses observed upstream and tributary forcing, excluding
post-origin target observations from through-route predictions. It starts at
Wilkins; a separate local test supplies observed Verona flow. It does not yet
validate Shasta/Keswick operations. All three event windows were examined in
earlier work, so these are conditional development hindcasts, not independent
forecast holdouts.

Each row below uses identical observation timestamps across all candidates.
RMSE is m3/s, lower is better. The complete comparison includes persistence and
the existing central tributary-transit alternative in the
[nine-row, five-model results](../../tools/validation/river_causal/README.md).

| Target and window | Existing zero-transit route | New translation | New storage | Matched hours / window |
|---|---:|---:|---:|---:|
| Verona, April pulse | 46.84 | 32.63 | 34.98 | 129 / 240 |
| Verona, April storm | 25.58 | 72.72 | 62.75 | 58.5 / 144 |
| Verona, November | 47.52 | 91.91 | 92.33 | 150.75 / 264 |
| Wilkins to Freeport, April pulse | 75.62 | 76.14 | 73.49 | 93 / 240 |
| Wilkins to Freeport, April storm | 71.00 | 113.64 | 108.69 | 75.25 / 144 |
| Wilkins to Freeport, November | 108.33 | 123.80 | 122.25 | 85.5 / 264 |
| Observed Verona to Freeport, April pulse | 92.46 | 86.63 | 85.24 | 217.5 / 240 |
| Observed Verona to Freeport, April storm | 65.66 | 39.70 | 39.25 | 80.25 / 144 |
| Observed Verona to Freeport, November | 104.93 | 94.49 | 94.17 | 250 / 264 |

![Matched Freeport flow comparisons](interface-river-comparison.png)

Local Freeport RMSE improves in all three windows. Most gain accompanies the
new geometry/timing and removal of the fixed target offset; adding storage to
the new translation changes local RMSE by only 1.40, 0.45 and 0.32 m3/s. Local
April MAE and negative bias worsen with storage. This is not a broad storage win.
The through-route storm and November regressions prevent operational promotion.

The expanded November observed upper-reach budget remains **-87.69 m3/s** on
246 covered hours; lower-reach residual is +6.82 and exterior residual -80.87.
The new upper route has approximately -92 m3/s bias on a different support. The
similar scale suggests that missing boundary/storage accounting deserves priority;
it does not identify a missing diversion or justify fitting an arbitrary source.

Geometry remains qualified: mainstem area/flow fits use pre-April measurements;
the lower Feather still uses an upstream Gridley 1987-1998 proxy. Freeport's
section relation is weak (R2 0.52), and channel ratings do not supply floodplain,
bank or backwater storage. The mapped geographic line postdates April.

Independent review caught a new experimental interface defect before event scoring:
exactly balanced reservoirs passed endpoint flows instead of their integrated
interval volumes. The corrected matrix-exponential cascade shares each integrated
interface flux between adjacent ledgers. Maximum exterior interval residual is
below **7.4e-9 m3**; maximum accumulated stage residual is **3.07e-6 m3**, about
3.7e-15 relative. Halving the integration step changes output by at most 0.119 m3/s.
Numerical conservation does not close the observed Sacramento budget.

Only **32-57%** of through-route windows survive source gaps and prescribed
initialization exclusions. All peak/recession timing checks remain gapped or
censored. **Travel-time validation remains unfinished.** An independent audit
recomputed all 45 score rows and masks and verified 39 underlying source files.

## Spill curves: better benchmark fidelity, no travel-time breakthrough

The field benchmark now runs the existing full `RiverTracer`, retaining lateral
state across internal segments, alongside the older segmented resetting helper.
The production dispersion law and its coefficients were unchanged. A discrete
mass-time hydrograph API supplies identical sampled first-station releases to the
two approaches. Numerical tests verify uniform-reach subdivision invariance,
complete pulse handoff, validation of inputs and retention of censored mass.

The frozen primary run has **132 comparisons** over nine previously used Maryland
releases. All original particle mass is retained in scores. All native runs recover
the full conservative mass, with reported budget residual zero; field recovery and
unobserved concentration tails remain separate uncertainties.

| Final-station comparison | Cases improving | Mean full-curve CDF distance, hours |
|---|---:|---:|
| Independent bridge-velocity proxy | 3 / 9 | 16.574 to 16.597 |
| Observed-centroid velocity, shape diagnostic only | 9 / 9 | 1.851 to 1.738 |

The conditional shape gain is about 6.1%, but observed travel speed has supplied
part of the answer. Independent travel errors remain severe: low-flow Monocacy
arrives about 54.34 hours too early. Final plumes remain too narrow in eight of
nine cases. Sparse bridge velocities do not establish reach-average active volume.

A separately declared **126-comparison robustness follow-up**, after the primary
results, kept all physical parameters fixed. Two additional seeds give conditional
mean distances 1.842 to 1.721 h and 1.839 to 1.726 h; the latter improves only seven
of nine cases. At 30 seconds, the low-flow Monocacy shape comparison reverses:
7.663 to 7.774 h. First-station null controls also expose RNG/integration effects.
Thus neither all-case improvement nor an isolated causal benefit from lateral
persistence is established. Full-engine continuity is the faithful benchmark;
reach geometry/storage and observed travel remain the larger physical gaps.

See [methods and complete spill results](../../tools/validation/river_hydrograph/PERSISTENT_CURVES.md).

## Verification, resources and next work

The compute checks passed 199 native Rust tests, 121 distinct focused Python tests
across the combined runs, strict Clippy, formatting, and a release WebAssembly
build. Repository seam, contract, references, mathematical/parameter documentation,
substance, validation-catalogue, data-flow and Python lint checks also passed.
UI source and controls are unchanged; generated reference links were refreshed.

Primary spill experiment: 41.31 CPU seconds; robustness: 55.07 CPU seconds.
The Sacramento job, including its 50 focused tests, used 2.37 CPU seconds and
approximately 136 MiB peak memory. Jobs ran with one CPU and an 8-GiB ceiling.
Weather and the normal research worker were restored/retained. Inputs, source
hashes, arrays and execution receipts are retained under
`/srv/fdmr-compute/research/interface-river-20261204a` and the chat's
`outputs/whole-system-increment` directory.

The next scientific priorities are now more specific:

1. Resolve upper Sacramento lateral flows, flood/bank storage and operations
   before fitting additional travel-time corrections; choose new continuous,
   independently reserved event support for peak/timing tests.
2. Constrain river active volume and transient storage with section/tracer data.
   Preserve complete spill curves; test curvature mechanisms only after the
   current velocity/volume error is separated.
3. Audit exact channel-land salt exchange and conservative Bay/Delta/coast salt
   and heat fluxes. Restart continuity and phase safety are prerequisites, not
   evidence that every coupled environmental budget is already closed.

The numerical repairs are retained. Routing/storage candidates remain research
settings, with their regressions visible. No new fourteen-day skill is claimed.
