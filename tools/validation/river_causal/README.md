# Causal Sacramento routing and independently constrained channel storage

This experiment tests the Wilkins–Verona–Freeport part of the river, where the
previous tributary-transit improvement at Verona became a pulse regression at
Freeport. It uses the existing frozen public April and November inputs. It
does not change production routing or use future target observations as input.

These are **conditional physical hindcasts**: future upstream and tributary
flows are observed, not forecasts available at the origin. April and November
have already been examined in other diagnostics; neither is an untouched
forecast holdout. Shasta/Keswick operations above Wilkins are outside this
experiment's tested boundary.

## Observed compute-server results, December 4, 2026

The local Verona–Freeport candidate improves on the existing zero-transit route
in all three windows. **That improvement does not transfer to the full
Wilkins–Freeport route.** The latter is slightly better during the April pulse
and worse in the April storm and November. No candidate is promoted.

All entries below are RMSE in m³/s, using identical observations across the
five alternatives within each row. “Existing0” is the anchored existing wave
rule with zero tributary transit; “existing central” adds the declared
historical-proxy tributary delays. Translation and storage both use the new
independent section-area relations and absolute upstream water inputs.

| Target and window | Covered / window hours | Persistence | Existing0 | Existing central | Translation | Storage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Through Verona, April pulse | 129 / 240 | 221.92 | 46.84 | 19.24 | 32.63 | 34.98 |
| Through Verona, April storm | 58.5 / 144 | 236.19 | 25.58 | 38.15 | 72.72 | 62.75 |
| Through Verona, November | 150.75 / 264 | 74.00 | 47.52 | 41.95 | 91.91 | 92.33 |
| Through Freeport, April pulse | 93 / 240 | 157.53 | 75.62 | 78.24 | 76.14 | 73.49 |
| Through Freeport, April storm | 75.25 / 144 | 395.43 | 71.00 | 90.90 | 113.64 | 108.69 |
| Through Freeport, November | 85.5 / 264 | 117.97 | 108.33 | 109.07 | 123.80 | 122.25 |
| Local Freeport, April pulse | 217.5 / 240 | 458.39 | 92.46 | 130.91 | 86.63 | 85.24 |
| Local Freeport, April storm | 80.25 / 144 | 541.15 | 65.66 | 71.99 | 39.70 | 39.25 |
| Local Freeport, November | 250 / 264 | 132.55 | 104.93 | 105.19 | 94.49 | 94.17 |

The new local mainstem translation times are about 10.34 hours in April and
10.73 hours in November, versus 20.85 and 21.67 hours from the existing wave
rule. This is evidence for testing the lower-reach geometry/timing assumption,
not measured validation of those new travel times: **all peak/recession timing
is censored or gapped**. Removing the fixed pre-origin offset also changes the
comparison; that offset was +6.55 m³/s locally in April and +18.73 m³/s in
November. These effects have not been individually attributed.

Storage's isolated contribution beyond the new translation is modest locally:
RMSE falls by only 1.40, 0.45 and 0.32 m³/s. Local April pulse/storm MAE actually
worsens from 67.14 to 67.38 and 30.46 to 30.52 m³/s, and their negative biases
also worsen. Storage therefore is not a general improvement even where RMSE
falls. Through Verona it worsens RMSE in the pulse and November; through
Freeport it slightly improves the new translation in all three windows but
still loses to the existing zero-transit route in the storm and November.

The absolute upper-route November bias is roughly −92 m³/s. Independently,
the simultaneous expanded upper water budget has an unresolved −87.69 m³/s
residual over 246 of the 264 November hours. The corresponding lower residual
is +6.82 m³/s; the exterior total is −80.87 m³/s. These are different supports
and methods, so their numerical difference is not an identified missing flow.
They both indicate that attenuation alone cannot supply the missing upper
water. Expanded exterior residuals remain +17.25 m³/s over 186 April-pulse
hours and −76.41 m³/s over 123 April-storm hours. Drain, diversion, return,
backwater and storage evidence remains necessary.

Support is a material limitation. The full chain's declared warmup is roughly
143 hours in April and 148 hours in November, restarting after missing forcing.
It retains only 39%, 52% and 32% of the three Freeport windows as covered
intervals. Individual legacy routes have much more coverage; they were
restricted to the same cohort for the comparison above. Different targets and
local/through modes have different cohorts: do not subtract their RMSEs to
allocate errors between reaches. A longer pre-origin history and independently
initialized uncertain storage state are needed before this could support an
operational forecast. The masks were not relaxed to improve these scores.

The corrected coupled integrator conserves water: maximum exterior interval
error is below 7.4×10⁻⁹ m³, with maximum accumulated stage error about
3.1×10⁻⁶ m³. Halving the time step changes storage flows by at most 0.119 m³/s
and RMS 0.0089 m³/s. This is negligible against the observed errors; numerical
integration accuracy is not the main limitation in this experiment. The
fine-grid causality result applies to the frozen 900 s native sources with
1,350 s maximum gaps; arbitrary hourly sources need a further cadence check.

[The compact results and receipt](20261204-summary.json) retain all nine
comparisons, including MAE, bias, NSE, covered volumes, per-candidate coverage,
budget residuals, convergence, code/input hashes and server paths. The exact
raw result, declaration and trajectories remain at
`/srv/fdmr-compute/research/interface-river-20261204a/river-causal`.
The bounded server job completed successfully with all 50 combined causal/land
tests passing, using 2.37 CPU seconds and about 136 MiB peak memory. Twelve
focused causal tests also passed locally. No production routing was changed.

## Frozen comparison

[plan.json](plan.json) fixes the windows, source hashes, channel measurements,
five cases, initialization, coverage and decision rules before their scores.
The runner writes the full derived parameters and code/input hashes to
`declaration.json` before evaluating any candidate.

| Case | Boundary and state information | Meaning |
| --- | --- | --- |
| Persistence | Target's pre-origin72h mean | Strong simple baseline during nearly steady flow |
| Existing zero-transit route | Production wave rule, archived section shapes, pre-origin target offset | Retains unresolved tributary gauge-to-mouth timing |
| Existing central-transit route | Same route plus frozen historical tributary sections | Repeats the previously proposed timing mechanism |
| Upstream translation | Upstream/tributary discharge and pre-April section-area relations | Absolute water flux, with no target offset |
| Upstream storage | Same sources, geometry and time scales as translation | Tests conservative attenuation instead of pure delay |

The existing rule is recomputed on the three-gauge subnetwork using the actual
production `_waves` implementation, unit calibration scales and1km elements.
It is not the all-gauge production reconstruction, nor a bit-for-bit repeat of
the older six-gauge discretization. The primary through-route never reads
post-origin Verona or Freeport flow. A separately labeled local Freeport test
uses measured Verona as its upstream boundary to isolate the lower reach.

For each mainstem section, all positive complete measurements from
April1,2016 to April1,2026 fit `A=a Q^b`. The independently specified storage
time is `K=integral(dA/dQ dx)`. Reference flow comes from the pre-origin
upstream and already joined tributary means. Translation uses `K` as a delay;
storage solves `K dQout/dt=Qin−Qout` through the four coupled segments
split at the Feather and American confluences. There is no extra mainstem
delay added to the reservoir. A matrix exponential integrates the entire
coupled chain and its interface flux integrals for linear external input.
The same integrated interface volume enters both adjacent ledgers. Stage and
whole-chain water balances are checked. Independent review caught an initial
endpoint-only handoff approximation; the plan records its correction before
the experiment author examined event scores.

This storage law is a hypothesis, **not measured reach storage**. Survey
sections do not supply bank/floodplain storage, and a local area/discharge
relation in tidal backwater is not necessarily a kinematic rating. Freeport's
fixed log-area fit is substantially weaker (`R²=0.52`) than the Wilkins and
Verona fits (`0.97/0.98`). Fits, counts, dates and reference-flow extrapolation
are retained. Lower Feather still uses Gridley's1987–1998 upstream geometry
proxy. The November2026 geographic line postdates April. Nothing here upgrades
these to modern reach-wide bathymetry or contaminant travel-time validation.

Each uninterrupted coupled chain starts at steady cumulative external input
and discards five times the sum of its time constants; every missing boundary
input restarts that chain. This is a spinup heuristic, not an observational
error bound. All candidates are scored on
one common cohort, with their individual availability also reported. Poor or
empty support is a result, not permission to fill gaps. Peak and recession
timing stay null where gaps or window boundaries censor them. A450s integration
check compares storage outputs at the original900s timestamps using the same
native linear forcing curves and unchanged parameters. Native timestamps must
align with the original grid; off-grid inputs cause refinement to fail rather
than silently use information beyond an exposed output time.

Simultaneous water budgets are reported separately, on common original and
expanded CDR−RCS−FWB support. Those added boundaries expand the control volume;
CDR−RCS is not a direct Knights Landing discharge and is not injected into the
causal route. Missing Sutter/Natomas flows, withdrawals, drainage, weir exchange,
tributary storage and flood/bank storage remain unresolved. A small budget
residual neither identifies its cause nor proves forecast skill.

## Run offline on the compute server

```sh
/home/fdmr/venv/bin/python tools/validation/river_causal/run.py \
  APRIL_FROZEN_DATA BYPASS_OBSERVATIONS NEW_OUTPUT
```

`APRIL_FROZEN_DATA` is the same ten-file input closure as the
[river budget experiment](../river_budget/README.md).
`BYPASS_OBSERVATIONS` is the unchanged public-source cache used by the
[bypass ledger](../river_operations/BYPASS.md); its manifest and raw bytes are
hash-checked. An existing output directory is rejected. NumPy, SciPy and the existing
`fdmr_py` installation are required; the latter is an import dependency of
the archived production `ChannelShape`. No network or new compilation is
needed. Use one CPU,8GiB and a180s timeout; preserve the weather reservation.

Output consists of `declaration.json`, `results.json` and `trajectories.npz`.
No candidate is selected for production. Interpret storage versus translation
first: they share the same independent geometry and absolute upstream budget.
Comparisons to the anchored existing route additionally change the constant
pre-origin offset and section-law assumptions. Any useful mechanism needs a
new event chosen independently and then an as-issued forcing contest.

The focused tests cover the analytic linear-input and repeated-time-constant
cascade solutions, exact interface and exterior mass integration, input/target
withholding, tributary composition, explicit gap restarts, storage derivative
integration, matching, empty support, substep causality and rejection of
off-grid native observations.
