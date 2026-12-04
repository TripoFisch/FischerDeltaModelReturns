# Covered river budgets, tributary timing and salinity initialization

These experiments ran on the new Bay compute container on December 3, 2026
(December 4 UTC). **Initialization improves salinity on our own solver across
three non-overlapping windows. The historical tributary-delay assumptions
improve Verona but worsen Freeport's release pulse.** The latter should not
be promoted to production.

The future river and boundary inputs come from the supplied historical archives.
Salinity archives contain observed, estimated and reference terms (including
reference DICU); the explicit `conditional-observed-boundaries` option does
not make every boundary an observation.
They isolate physical routing and initial-state effects; they do not measure
the error of an as-issued weather/operations forecast. This work does not
establish that we beat DSM2, CNRFC or other issued forecasts at fourteen days.
That requires the separately operating matched forecast contest.

The subsequent [recent-storm rainfall audit](recent-storm-weather-audit.md)
checks the actual rain ingested during the last three weeks and identifies
missing week-two forecast weather and incomplete local Delta rain physics.

## River timing: a useful improvement with a downstream failure

The frozen April experiment uses an April 8 release pulse and a later April
storm. Initial offsets use only the preceding 72 hours. Downstream target
observations after the origin are withheld from predictions. Every predictor in a row is scored
against exactly the same observations, excluding estimated flows, missing
native steps and unsupported interpolation. The zero-transit comparator uses
the same mainstem routing and observed tributary flows as the new cases.

| Target / window | Matched samples | Zero tributary transit RMSE, m³/s | Central historical transit RMSE, m³/s | Change in RMSE |
|---|---:|---:|---:|---:|
| Verona / pulse | 868 | 85.41 | 33.12 | **61.2% lower** |
| Verona / storm | 453 | 95.40 | 75.89 | **20.5% lower** |
| Freeport / pulse | 957 | 69.39 | 117.84 | **69.8% higher** |
| Freeport / storm | 500 | 98.34 | 91.12 | 7.3% lower |
| Tidally filtered Freeport / pulse | 239 | 47.58 | 101.10 | **112.5% higher** |
| Tidally filtered Freeport / storm | 125 | 86.04 | 80.20 | 6.8% lower |

The first four rows use quarter-hour samples; filtered Freeport uses hourly
samples and its own pre-origin baseline. This is a separate observed target,
not a claim that we reproduce the provider's tidal filter. All three nonzero
speed cases improve Verona in both windows; all worsen Freeport in the pulse.
The improvement is therefore not a robust downstream solution.

After seeing that result, a separately labelled exploratory comparison held
the central delays fixed and applied each tributary component alone. At
Freeport, pulse RMSE rises from 69.39 to 87.66 m³/s with Feather/Bear alone,
or 80.57 with American alone; together it rises to 117.84. Both components
also worsen filtered Freeport. **American timing alone cannot explain the
failure.** Existing mainstem routing, storage, flow composition and reach
geometry need investigation. The existing Verona-to-Freeport delay of
20.85 hours over 52.86 km was held fixed; this experiment does not validate it.

![Matched tributary timing cases, component diagnosis and covered river residuals](river-budget-validation.png)

### Historical geometry and what the timing scores cannot tell us

The lower-Feather relation transfers upstream Gridley cross-section
measurements from **1987–1998** to another reach. The pre-origin flows are
within that historical sample's flow range; the concern is spatial transfer
and geometry age. The lower-Feather gauge had no corresponding measured
cross sections in the retrieved archive. Bear and American use their own
pre-April measurements; American's log-area fit has R² about **0.48**.
None proves that one gauged section represents a whole contemporary reach.

The plan declares wave speed as 1.5 times section water velocity, with half,
central and double-speed sensitivity cases. Central gauge-to-mouth delays
are 19.72 hours for Feather, 16.87 for Bear and 28.05 for American. These are
assumptions, not measured travel times or probability bounds. The static
river geography was built after the April event. Pure translation omits
attenuation, changing celerity, backwater and channel/floodplain storage.

Gaps prevent reliable downstream crest and recession identification in this
comparison. Lower RMSE does not establish accurate arrival, peak or late-tail
timing. Hydraulic wave timing also differs from solute travel and dispersion.
A spill still requires validation of the complete mass-through-time curve
entering the Delta, including tracer velocity, mixing and storage exchange.

## The river water budget is still unresolved

Each control volume includes the tributary channels between their gauges
and confluences. All included boundary flows are integrated simultaneously
over their common valid time support. The residual is **measured inflow minus
measured outflow**. It contains storage change, omitted inputs/withdrawals and
measurement error; it is not an observed diversion or a fitted runoff term.

| Reach | Pulse mean residual, m³/s / covered hours | Storm mean residual, m³/s / covered hours |
|---|---:|---:|
| Keswick–Bend | −2.02 / 240.0 | −17.46 / 143.75 |
| Bend–Colusa | −4.85 / 240.0 | −36.63 / 143.75 |
| Colusa–Wilkins | +2.39 / 239.5 | +6.95 / 143.75 |
| Wilkins–Verona | −8.53 / 217.0 | −59.00 / 127.25 |
| Verona–Freeport | −1.33 / 217.5 | −19.17 / 132.0 |

These rows have different time support and **must not be summed**. A separate
whole-network ledger uses Keswick plus eight included tributary gauges against
Freeport on one common set of intervals, without internal mainstem gauges:

| Window | Coverage | Unresolved volume | Mean residual | Residual / measured outflow |
|---|---:|---:|---:|---:|
| Pulse | 240 / 240 hours | −20.97 million m³ | −24.27 m³/s | −3.32% |
| Storm | 139 / 144 hours | −63.13 million m³ | −126.15 m³/s | −14.75% |

The storm deficit is materially larger. It is a priority for diagnosis, not
evidence identifying the missing process. Mill Creek remains excluded until
its managed branches and mapped confluence are resolved. Lower Feather already
contains Yuba and upstream operations; adding them again would double-count.
Diversions, bypasses, returns, smaller inflows and changing storage remain
incomplete. A small residual would not itself prove closure.

## Salinity: gains survive three full fourteen-day tests

The paired branches use identical own-solver water, boundaries and saved
initial state. One branch receives a single optimal-interpolation analysis at
the origin, using observations at or before it; the other runs freely. Eight
stations are withheld throughout.
The fixed settings are 10 km correlation length, error ratio 0.25, a 25-hour
analysis window, and log-space EC excess over 100 µS/cm. No new settings were
chosen from these scores.

Each window has seven days of own-water warmup and **336 hours** of paired
evaluation, with all **112 of 112 station-day bins** covered. The dates are
non-overlapping, but share the parent archive and frozen post-event geometry.
They may overlap dates used in the older HYDRO exploration; they are not an
untouched independent validation of all historical parameter choices.

| Origin, UTC | Mean relative daily-mean EC error: free → initialized | Reduction over all days | Day 14 reduction | Stations with lower daily-mean MAE |
|---|---:|---:|---:|---:|
| September 3, 08:00 | 49.27% → 29.06% | **41.0%** | 23.5% | 6 / 8 |
| October 3, 08:00 | 30.96% → 15.23% | **50.8%** | 43.2% | 7 / 8 |
| November 2, 08:00 | 23.06% → 13.74% | **40.4%** | 32.3% | 8 / 8 |

The metric averages each station-day's absolute error in daily-mean EC divided
by its observed daily mean, with equal weights. It is not hourly RMSE or an
error percentage in total salt mass. Station MAEs and all lead-day results are
retained beside this aggregate.

**Failures remain visible:** Port Chicago daily-mean MAE worsens in September
(1,415.9 → 1,767.6 µS/cm) and October (12.3% higher). Prisoners Point worsens
in September (9.47 → 11.40 µS/cm). A broad correction can harm places where
the free state is already closer; boundary-proximal corrections warrant a
separate, prespecified comparison rather than choosing settings from these
verification gauges.

![Salinity initialization benefit and station exceptions across three windows](salinity-conditional-20261204.png)

All **3,099 model ground cells remain dry** in every window. This is simulated
wetness, not an observed inundation check. These runs do not validate flooded
bank exchange, inundated geometry or salt storage during actual flooding.
Observed future boundaries, latest-revision observations and current geometry
also prevent treating these as historical as-issued fourteen-day forecasts.

## What to improve next

1. **Close the Sacramento-to-Delta accounting gaps.** Resolve Mill Creek's
   managed topology; obtain synchronized bypass, diversion and return flows;
   pair river levels with storage geometry. Test whether those measured terms
   explain the storm residual on the same covered intervals, without fitting
   missing flows to the target gauge.
2. **Replace the historical reach proxies.** Prioritize contemporary lower
   Feather and American cross sections and the Verona-to-Freeport reach.
   Test attenuation, flow-varying timing and storage against independent pulses
   and storms. Keep observed discharge-wave validation separate from spill
   tracer/dispersion validation.
3. **Keep testing salinity initialization.** Retain a prospective shadow branch,
   address the recurrent Port Chicago degradation in a declared experiment,
   and include a verified wet floodplain event. Production assimilation stays
   disabled until the broader checks support promotion.
4. **Score actual forecast uncertainty.** Complete the matched contest using
   the exact issue-time source forecasts, persistence and our own solver on
   common station/lead samples. Coherent operations and weather ensembles,
   complete 336-hour input support and calibrated interval scores are still
   required for a useful probabilistic fourteen-day outlook.

## Reproducibility and compute evidence

The river experiment's [method and result artifacts](../../tools/validation/river_budget/README.md)
retain its frozen plans, historical measurement provenance, input/code hashes,
all cases and covered ledgers. Independent recomputation checked the stored
trajectory scores; the component run preserves all 54 primary trajectory
arrays and 168 native/daily score dictionaries exactly. The stricter cohort
policy differs from the earlier April report: compare within this report.

The [salinity artifacts and portable workflow](../../tools/validation/assimilation/README.md#portable-conditional-event-replays)
retain full coverage, withheld scores, numerical budgets, runtime receipts
and source hashes. Before accepting new windows, the November 19 reference
was replayed on the new server. All 3,793 compared scientific numeric fields
passed the prespecified absolute-plus-relative tolerance of 10⁻¹². Water,
free predictions, initial and branch states were bit-identical. Reported
initialized daily means and numerical fields differed within the documented
tolerance; initialized prediction and final-state hashes differed. Raw
initialized arrays were not retained for a pointwise difference bound. An initial observation-store
mismatch was diagnosed and retained, then corrected using the reference
snapshot's exact hash.

Each new salinity replay used about 80–112 CPU seconds and 0.80–1.05 GiB peak
memory under a one-CPU/eight-GiB cap. Two slots ran within the existing shared
container allocation; the standard queue workers were restored afterward.
Scientific inputs and binaries were frozen outside the live runner. These
experiments change research tools and evidence, not the published forecast's
physics or assimilation setting.
