# Freeport: separate upstream water, local timing and gauge offsets

The new local-boundary experiment finds a real improvement on the April
release pulse, but **no fixed lag wins both examined events**. It does not
justify promoting the old geometry or a faster speed multiplier.

`freeport_plan.json` was declared on 4 December 2026 at 16:44:37 UTC, after
the earlier April regressions were known and before these local cases were
scored. `freeport_diagnose.py` ran on the new compute server using exactly
the primary experiment's frozen input bytes. These are exploratory physical
diagnostics with observed future inflows, not issued forecasts or holdouts.
Original plans and results remain unchanged.

![Local Freeport timing and simultaneous budgets](freeport-diagnosis.png)

## What actually improves

Every row shares the same target timestamps within each column. RMSE is in
m³/s; instantaneous and provider-filtered discharge remain separate targets.

| Fixed case | Pulse, instantaneous | Pulse, filtered | Storm, instantaneous | Storm, filtered |
|---|---:|---:|---:|---:|
| Whole river, zero tributary offset | 72.15 | 49.29 | 116.91 | 107.12 |
| Whole river, central old proxy | 123.42 | 105.99 | 107.13 | 98.62 |
| Observed Verona, no delay | 71.40 | 46.73 | 34.03 | 23.27 |
| Observed Verona, old wave delay | 92.59 | 72.73 | 65.46 | 59.44 |
| Old wave plus American gauge offset | 131.12 | 116.15 | 76.49 | 72.79 |
| Material-delay stress | 195.89 | 182.97 | 104.76 | 100.81 |
| Observed Verona, half old wave delay | **59.39** | **28.56** | 40.68 | 33.14 |
| Old wave, absolute flux | 95.47 | 75.00 | 69.34 | 61.72 |

The old 52.855 km Verona–Freeport reach has a 20.85-hour wave delay. The
American confluence-to-Freeport delay is 10.89 hours; the old American
gauge-to-confluence estimate adds another 28.05 hours. Varying these
separately shows that the large gauge offset worsens both events. Using
material delays, 1.5 times the wave delays, worsens them further. A water
particle and a flow wave cannot share a validated travel-time claim.

Halving the local wave delay improves pulse RMSE by 17.7% for instantaneous
flow and 42.1% for filtered flow against the whole-river zero-offset anchor.
The later storm instead favors the no-delay local diagnostic. That local
case uses future measured Verona flow and removes upstream error; its
improvement is evidence about where the error enters, not usable forecast
skill at a 14-day lead. It does not prove instantaneous physical travel.

Removing the pre-origin flux offset barely changes the conclusion: the
fixed offsets are only +6.55 m³/s instantaneous and +4.01 m³/s filtered.
They cannot explain the much larger timing regression. Nothing is fitted
to a pulse crest, event volume or post-origin bias.

Coverage matters. Pulse scoring retains 868/960 instantaneous observations
and 217/240 filtered observations; storm scoring retains 365/576 and
90/144. Longer shifts and native gaps reduce the common cohort. Covered
intervals for native excess-volume scoring are 216.5/90.5 hours
instantaneous and 215/87 hours filtered. These differ from the budget
coverage below. Missing edges/gaps censor peak and recession estimates;
there is no identified travel-time measurement from these event crests.
The recomputed anchor is therefore 72.15, not the earlier 69.39; comparisons
must not subtract scores obtained on different cohorts.

## Locate unresolved water on one common clock

All six boundaries—Wilkins, FSB, Bear, Verona, American and Freeport—are
integrated over exactly the same valid intervals. Verona cancels as an
internal boundary, with zero numerical cancellation error. FSB already
contains Yuba; Yuba is never added again.

| Period | Common coverage | Wilkins → Verona | Verona → Freeport | Exterior Wilkins → Freeport |
|---|---:|---:|---:|---:|
| Pre-origin 72 hours | 72 h | −40.79 | −6.35 | −47.13 |
| Release pulse | 217/240 h | −8.53 | −1.68 | −10.21 |
| Later storm | 127.25/144 h | −59.00 | −20.80 | −79.80 |

Values are mean measured inflow minus outflow, in m³/s. Negative values
mean measured outflow exceeds included inflow. They can reflect omitted
inflow/returns, storage release, or measurement error. They are **not
measured diversions or fitted storage**. Unlike earlier reach summaries
with differing coverage, these adjacent residuals are additive on their
declared common support.

## Next physical work and promotion gate

Collect and reconcile Colusa Basin Drain/Knights Landing outfall, Sutter
Bypass/Natomas Cross Canal, Fremont/Yolo exchanges and irrigation returns
upstream of Verona. Below Verona, include Sacramento Weir operations,
withdrawals/returns and American/mainstem tidal storage. A diversion alone
has the wrong sign to explain an outflow excess; missing terms and storage
must be observed before attributing the residual.

Obtain contemporary cross-sectional area and water level across the
Verona–Freeport and lower American reaches over changing discharge. Validate
water travel independently of flood-wave celerity. Replace the fixed
translation with conservative routing that can represent backwater and
variable storage only after those data constrain it. The existing Freeport
low-flow area fit is nearly constant; it does not establish a reliable
celerity law. November geography postdates the April events, and the
Feather proxy remains the old upstream Gridley record from 1987–1998.

Any changed routing needs a separately frozen independent event, matched
gauges and operations, the same gap policy, and full volume/rising/falling
limb scoring before promotion. A repeat of these already-seen events cannot
serve as that holdout.

Compact results: `results/freeport-local.json`; full arrays and execution
receipt are identified in `../river_hydrograph/field_receipt.json`.
Reproduce with `python tools/validation/river_budget/freeport_diagnose.py
REGION FROZEN_DATA NEW_OUTPUT`, then `freeport_plot.py RESULT_JSON FIGURE`.
